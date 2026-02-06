#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="${ROOT_DIR}/.venv"
LOG_DIR="${ROOT_DIR}/logs"
RUN_DIR="${ROOT_DIR}/run"
PYTHON_BIN="${PYTHON_BIN:-python3}"

action="${1:-prepare}"

create_dirs() {
  mkdir -p "${LOG_DIR}" "${RUN_DIR}"
}

ensure_venv() {
  if [[ ! -d "${VENV_DIR}" ]]; then
    echo "[deploy] creating venv at ${VENV_DIR}"
    "${PYTHON_BIN}" -m venv "${VENV_DIR}"
  else
    echo "[deploy] venv exists: ${VENV_DIR}"
  fi
}

venv_python() {
  echo "${VENV_DIR}/bin/python"
}

requirements_satisfied() {
  local py
  py="$(venv_python)"
  if [[ ! -x "${py}" ]]; then
    return 1
  fi

  while IFS= read -r line || [[ -n "${line}" ]]; do
    line="${line%%#*}"
    line="$(echo "${line}" | tr -d '[:space:]')"
    [[ -z "${line}" ]] && continue

    local pkg="${line%%=*}"
    pkg="${pkg%%<*}"
    pkg="${pkg%%>*}"
    [[ -z "${pkg}" ]] && continue

    if ! "${py}" -m pip show "${pkg}" >/dev/null 2>&1; then
      echo "[deploy] missing dependency: ${pkg}"
      return 1
    fi
  done < "${ROOT_DIR}/requirements.txt"

  return 0
}

install_requirements_if_needed() {
  local py
  py="$(venv_python)"

  if requirements_satisfied; then
    echo "[deploy] dependencies already satisfied, skip installation"
    return 0
  fi

  echo "[deploy] installing dependencies"
  "${py}" -m pip install -U pip setuptools wheel
  "${py}" -m pip install -r "${ROOT_DIR}/requirements.txt"
}

ensure_env_file() {
  if [[ ! -f "${ROOT_DIR}/.env" ]]; then
    echo "[deploy] .env not found, creating from .env.example"
    cp "${ROOT_DIR}/.env.example" "${ROOT_DIR}/.env"
  else
    echo "[deploy] .env exists"
  fi
}

check_env() {
  local ok=1
  [[ -d "${VENV_DIR}" ]] || { echo "[deploy] missing: .venv"; ok=0; }
  [[ -f "${ROOT_DIR}/.env" ]] || { echo "[deploy] missing: .env"; ok=0; }

  if [[ -d "${VENV_DIR}" ]]; then
    if requirements_satisfied; then
      echo "[deploy] dependency check: ok"
    else
      echo "[deploy] dependency check: missing packages"
      ok=0
    fi
  fi

  if [[ "${ok}" -eq 1 ]]; then
    echo "[deploy] environment ready"
  else
    echo "[deploy] environment not ready"
    return 1
  fi
}

prepare_env() {
  create_dirs
  ensure_venv
  install_requirements_if_needed
  ensure_env_file
  check_env
}

case "${action}" in
  prepare)
    prepare_env
    ;;
  check)
    check_env
    ;;
  *)
    echo "Usage: $0 [prepare|check]"
    exit 1
    ;;
esac
