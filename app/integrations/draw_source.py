import json
import time
from datetime import datetime

import httpx

from app.core.config import settings


class DrawSourceAdapter:
    _cache: dict[str, tuple[float, dict]] = {}

    def fetch_by_issue(self, issue: str) -> dict | None:
        now = time.time()
        cached = self._cache.get(issue)
        if cached and now < cached[0]:
            return cached[1]

        if settings.draw_source_mode == "remote":
            payload = self._fetch_remote(issue)
        else:
            payload = self._fetch_mock(issue)

        if payload:
            expire_at = now + max(30, settings.draw_cache_ttl_seconds)
            self._cache[issue] = (expire_at, payload)
        return payload

    def _fetch_mock(self, issue: str) -> dict:
        return {
            "issue": issue,
            "red_balls": "01,08,14,22,26,31",
            "blue_ball": "09",
            "draw_time": datetime.utcnow().isoformat(),
            "raw_payload": "{\"source\":\"mock\"}",
        }

    def _fetch_remote(self, issue: str) -> dict | None:
        if not settings.draw_source_url_template:
            return None

        url = settings.draw_source_url_template.format(issue=issue)
        retries = max(1, settings.draw_source_retry_times)
        for i in range(retries):
            try:
                with httpx.Client(timeout=settings.draw_source_timeout_seconds) as client:
                    resp = client.get(url)
                if resp.status_code != 200:
                    raise RuntimeError(f"bad status: {resp.status_code}")
                payload = resp.json()
                normalized = self._normalize_remote_payload(payload, issue)
                if normalized:
                    return normalized
            except (httpx.HTTPError, ValueError, RuntimeError):
                if i == retries - 1:
                    return None
                # Linear backoff: 0.5s, 1.0s, 1.5s...
                time.sleep(0.5 * (i + 1))
        return None

    def _normalize_remote_payload(self, payload: dict, issue: str) -> dict | None:
        data = payload
        if isinstance(payload.get("data"), dict):
            data = payload["data"]

        reds = data.get("red_balls") or data.get("redBalls") or data.get("red")
        blue = data.get("blue_ball") or data.get("blueBall") or data.get("blue")
        draw_time = data.get("draw_time") or data.get("drawTime") or datetime.utcnow().isoformat()

        red_normalized = self._normalize_reds(reds)
        blue_normalized = self._normalize_blue(blue)
        if not red_normalized or not blue_normalized:
            return None

        issue_value = str(data.get("issue") or issue)
        return {
            "issue": issue_value,
            "red_balls": red_normalized,
            "blue_ball": blue_normalized,
            "draw_time": str(draw_time),
            "raw_payload": json.dumps(payload, ensure_ascii=False),
        }

    def _normalize_reds(self, value: object) -> str | None:
        if isinstance(value, list):
            nums = value
        elif isinstance(value, str):
            txt = value.replace("|", ",").replace(" ", ",")
            nums = [x for x in txt.split(",") if x]
        else:
            return None
        if len(nums) != 6:
            return None

        out: list[str] = []
        for v in nums:
            try:
                n = int(v)
            except (TypeError, ValueError):
                return None
            if n < 1 or n > 33:
                return None
            out.append(f"{n:02d}")
        return ",".join(out)

    def _normalize_blue(self, value: object) -> str | None:
        try:
            n = int(str(value))
        except (TypeError, ValueError):
            return None
        if n < 1 or n > 16:
            return None
        return f"{n:02d}"
