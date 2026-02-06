# Feishu Integration

## 1. Create Bot

1. Create a custom bot in Feishu group.
2. Configure event callback URL: `POST /api/v1/feishu/events`.
3. For notifications, set `FEISHU_WEBHOOK_URL` in `.env`.
4. For image downloading, set `FEISHU_APP_ID` and `FEISHU_APP_SECRET` in `.env`.
5. Optional callback token verification: set `FEISHU_VERIFICATION_TOKEN`.

## 2. Current MVP Event Contract

MVP supports two event shapes:

```json
{"event": {"image_key":"..."}}
```

```json
{
  "event": {
    "message": {
      "message_type": "image",
      "content": "{\"image_key\":\"img_v3_xxx\"}"
    }
  }
}
```

If credentials are present, service will download image bytes by `image_key` before OCR.

## 4. Idempotency

Service stores `event_id` in `processed_events` and ignores duplicated callback events.

## 3. Security (TODO)

1. Verify request signature from Feishu headers.
2. Add idempotency based on event id.
3. Restrict callback source IP if needed.
