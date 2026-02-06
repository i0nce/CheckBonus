from app.core.config import settings


def test_ticket_create_and_check_flow(client):
    create_payload = {
        "issue": "2026001",
        "red_balls": "01,08,14,22,26,31",
        "blue_ball": "09",
        "bet_count": 1,
        "amount": 2,
        "image_hash": "manual-001",
    }
    create_resp = client.post("/api/v1/tickets", json=create_payload)
    assert create_resp.status_code == 200
    ticket = create_resp.json()
    assert ticket["status"] == "WAIT_DRAW"

    check_resp = client.post("/api/v1/jobs/check-now")
    assert check_resp.status_code == 200
    body = check_resp.json()
    assert body["checked"] == 1

    list_resp = client.get("/api/v1/tickets")
    assert list_resp.status_code == 200
    items = list_resp.json()
    assert len(items) == 1
    assert items[0]["status"] == "CHECKED"
    assert items[0]["check_result"] is not None


def test_feishu_real_event_image_parsing(client):
    payload = {
        "event": {
            "message": {
                "message_type": "image",
                "content": "{\"image_key\":\"img_v3_123\"}",
            }
        }
    }
    resp = client.post("/api/v1/feishu/events", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert body["ok"] is True
    assert "ticket_id" in body


def test_feishu_event_id_idempotent(client):
    payload = {
        "header": {"event_id": "evt-1001"},
        "event": {
            "message": {
                "message_type": "image",
                "content": "{\"image_key\":\"img_v3_once\"}",
            }
        },
    }
    first = client.post("/api/v1/feishu/events", json=payload)
    second = client.post("/api/v1/feishu/events", json=payload)
    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["message"] == "ignored: duplicate event"


def test_feishu_verification_token(client):
    settings.feishu_verification_token = "token-abc"
    try:
        payload = {
            "token": "wrong",
            "event": {"message": {"message_type": "image", "content": "{\"image_key\":\"img_v3_x\"}"}},
        }
        resp = client.post("/api/v1/feishu/events", json=payload)
        assert resp.status_code == 401
    finally:
        settings.feishu_verification_token = ""
