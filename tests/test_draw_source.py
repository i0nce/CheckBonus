from app.integrations.draw_source import DrawSourceAdapter


def test_normalize_remote_payload():
    adapter = DrawSourceAdapter()
    payload = {
        "data": {
            "issue": "2026001",
            "redBalls": [1, 8, 14, 22, 26, 31],
            "blueBall": 9,
            "drawTime": "2026-01-01 21:30:00",
        }
    }
    out = adapter._normalize_remote_payload(payload, "2026001")
    assert out is not None
    assert out["issue"] == "2026001"
    assert out["red_balls"] == "01,08,14,22,26,31"
    assert out["blue_ball"] == "09"


def test_mock_fetch_cache():
    adapter = DrawSourceAdapter()
    one = adapter.fetch_by_issue("2026001")
    two = adapter.fetch_by_issue("2026001")
    assert one is not None
    assert two is not None
    assert one["issue"] == two["issue"]
