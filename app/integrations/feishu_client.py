import time

import httpx

from app.core.config import settings


class FeishuClient:
    _token_value: str = ""
    _token_expire_at: float = 0.0

    def __init__(self) -> None:
        self.base_url = "https://open.feishu.cn/open-apis"

    def download_image(self, image_key: str) -> bytes | None:
        if not settings.feishu_download_enabled:
            return None
        if not settings.feishu_app_id or not settings.feishu_app_secret:
            return None

        token = self._get_tenant_access_token()
        if not token:
            return None

        url = f"{self.base_url}/im/v1/images/{image_key}"
        headers = {"Authorization": f"Bearer {token}"}
        params = {"type": "message"}
        try:
            with httpx.Client(timeout=10.0) as client:
                resp = client.get(url, headers=headers, params=params)
            if resp.status_code != 200:
                return None
            return resp.content
        except httpx.HTTPError:
            return None

    def _get_tenant_access_token(self) -> str:
        now = time.time()
        if self._token_value and now < self._token_expire_at:
            return self._token_value

        url = f"{self.base_url}/auth/v3/tenant_access_token/internal"
        payload = {
            "app_id": settings.feishu_app_id,
            "app_secret": settings.feishu_app_secret,
        }
        try:
            with httpx.Client(timeout=10.0) as client:
                resp = client.post(url, json=payload)
            if resp.status_code != 200:
                return ""
            data = resp.json()
        except (httpx.HTTPError, ValueError):
            return ""

        if data.get("code") != 0:
            return ""

        token = str(data.get("tenant_access_token", ""))
        expire = int(data.get("expire", 7200))
        if not token:
            return ""

        # Keep 120s safety margin.
        self._token_value = token
        self._token_expire_at = now + max(60, expire - 120)
        return self._token_value
