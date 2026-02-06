# API

## Health

### GET `/health`

Response:

```json
{"status":"ok"}
```

## Tickets

### POST `/api/v1/tickets`

Request:

```json
{
  "issue":"2026001",
  "red_balls":"01,08,14,22,26,31",
  "blue_ball":"09",
  "bet_count":1,
  "amount":2,
  "ticket_no":"optional",
  "purchase_time":"optional",
  "source_image_url":"optional",
  "image_hash":"hash"
}
```

Response:

```json
{
  "id":1,
  "issue":"2026001",
  "red_balls":"01,08,14,22,26,31",
  "blue_ball":"09",
  "bet_count":1,
  "amount":2,
  "status":"WAIT_DRAW",
  "check_result":null
}
```

### GET `/api/v1/tickets`

Response: `TicketOut[]`

## Feishu Callback

### POST `/api/v1/feishu/events`

1. URL verification:

```json
{"type":"url_verification","challenge":"abc"}
```

2. Message event (MVP simplified):

```json
{
  "event": {
    "image_key": "img_v3_xxx"
  }
}
```

3. Message event (real image message shape):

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

## Jobs

### POST `/api/v1/jobs/check-now`

Trigger one round of checking immediately.

Response:

```json
{"checked":1,"waiting":1}
```
