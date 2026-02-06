#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="${ROOT_DIR}/.venv"
LOG_DIR="${ROOT_DIR}/logs"
RUN_DIR="${ROOT_DIR}/run"
PID_FILE="${RUN_DIR}/checkbonus.pid"
APP_LOG="${LOG_DIR}/app.log"

APP_HOST="${APP_HOST:-0.0.0.0}"
APP_PORT="${APP_PORT:-8000}"

action="${1:-start}"

is_running() {
  if [[ ! -f "${PID_FILE}" ]]; then
    return 1
  fi
  local pid
  pid="$(cat "${PID_FILE}")"
  if [[ -z "${pid}" ]]; then
    return 1
  fi
  if kill -0 "${pid}" >/dev/null 2>&1; then
    return 0
  fi
  return 1
}

check_runtime_ready() {
  if [[ ! -x "${VENV_DIR}/bin/uvicorn" ]]; then
    echo "[service] runtime not ready: ${VENV_DIR}/bin/uvicorn not found"
    echo "[service] run: ./scripts/deploy.sh prepare"
    return 1
  fi
  if [[ ! -f "${ROOT_DIR}/.env" ]]; then
    echo "[service] .env not found"
    echo "[service] run: ./scripts/deploy.sh prepare"
    return 1
  fi
  mkdir -p "${LOG_DIR}" "${RUN_DIR}"
}

start_app() {
  check_runtime_ready

  if is_running; then
    echo "[service] app already running (pid=$(cat "${PID_FILE}"))"
    return 0
  fi

  echo "[service] starting app on ${APP_HOST}:${APP_PORT}"
  (
    cd "${ROOT_DIR}"
    export PYTHONPATH="${ROOT_DIR}:${PYTHONPATH:-}"
    nohup "${VENV_DIR}/bin/uvicorn" app.main:app --host "${APP_HOST}" --port "${APP_PORT}" >>"${APP_LOG}" 2>&1 &
    echo $! >"${PID_FILE}"
  )

  sleep 2
  if command -v curl >/dev/null 2>&1; then
    if curl -fsS "http://127.0.0.1:${APP_PORT}/health" >/dev/null; then
      echo "[service] started successfully (pid=$(cat "${PID_FILE}"))"
      return 0
    fi
  fi
  echo "[service] started (pid=$(cat "${PID_FILE}")), health check skipped/failed"
}

stop_app() {
  if ! is_running; then
    echo "[service] app is not running"
    rm -f "${PID_FILE}"
    return 0
  fi

  local pid
  pid="$(cat "${PID_FILE}")"
  echo "[service] stopping app (pid=${pid})"
  kill "${pid}" >/dev/null 2>&1 || true

  for _ in {1..10}; do
    if ! kill -0 "${pid}" >/dev/null 2>&1; then
      rm -f "${PID_FILE}"
      echo "[service] stopped"
      return 0
    fi
    sleep 1
  done

  echo "[service] force killing app (pid=${pid})"
  kill -9 "${pid}" >/dev/null 2>&1 || true
  rm -f "${PID_FILE}"
}

status_app() {
  if is_running; then
    echo "[service] running (pid=$(cat "${PID_FILE}"))"
    echo "[service] log: ${APP_LOG}"
  else
    echo "[service] stopped"
  fi
}

case "${action}" in
  start)
    start_app
    ;;
  stop)
    stop_app
    ;;
  restart)
    stop_app
    start_app
    ;;
  status)
    status_app
    ;;
  *)
    echo "Usage: $0 [start|stop|restart|status]"
    exit 1
    ;;
esac
