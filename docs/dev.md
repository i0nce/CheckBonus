# Development Notes

## Directory

```text
app/
  api/
  core/
  db/
  integrations/
  jobs/
  models/
  repositories/
  schemas/
  services/
```

## Current MVP Design Decisions

1. OCR uses deterministic mock parser in `app/integrations/ocr.py`, and can consume downloaded image bytes.
2. Draw source supports `mock` and `remote` mode in `app/integrations/draw_source.py`.
3. Prize rules are fixed demo values in `app/services/check_service.py`.
4. DB defaults to SQLite for speed.
5. Draw adapter has retry and in-memory TTL cache.
6. Feishu callback supports optional token verification and event idempotency by `event_id`.

## Production TODO

1. Replace mock OCR with cloud OCR adapter and confidence threshold.
2. Configure official draw source URL and payload mapping.
3. Add structured logging and request tracing.
4. Add Alembic migrations.
5. Add tests for parser, checker, and API.
