# Quickstart

## 0. One-Click Deploy

```bash
./scripts/deploy.sh prepare
./scripts/service.sh start
```

Common commands:

```bash
./scripts/deploy.sh check
./scripts/service.sh status
./scripts/service.sh restart
./scripts/service.sh stop
```

Optional env vars:

```bash
APP_PORT=8001 ./scripts/service.sh start
```

Deploy behavior:

1. `deploy.sh` 会检测 `.venv`、`.env` 和依赖是否已满足。
2. 环境已满足时会跳过依赖安装，不重复执行 `pip install`。

## 1. Prerequisites

1. Python 3.11+
2. pip

## 2. Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## 3. Run

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 4. Verify

```bash
curl http://127.0.0.1:8000/health
```

Expected:

```json
{"status":"ok"}
```

## 5. Demo Flow

1. Create one ticket manually:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/tickets \
  -H 'Content-Type: application/json' \
  -d '{
    "issue":"2026001",
    "red_balls":"01,08,14,22,26,31",
    "blue_ball":"09",
    "bet_count":1,
    "amount":2,
    "image_hash":"demo-hash-001"
  }'
```

2. Trigger draw check now:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/jobs/check-now
```

3. Query ticket list:

```bash
curl http://127.0.0.1:8000/api/v1/tickets
```

## 6. Run Tests

```bash
PYTHONPATH=. pytest -q
```
