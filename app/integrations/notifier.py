import json

import httpx

from app.core.config import settings


class FeishuNotifier:
    async def send_text(self, text: str) -> bool:
        if not settings.feishu_webhook_url:
            print(f"[notify-skip] {text}")
            return False

        payload = {"msg_type": "text", "content": {"text": text}}
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(settings.feishu_webhook_url, json=payload)
            return resp.status_code == 200

    def format_result_message(self, ticket_id: int, issue: str, hit_red: int, hit_blue: bool, level: str, prize: int) -> str:
        body = {
            "ticket_id": ticket_id,
            "issue": issue,
            "hit_red": hit_red,
            "hit_blue": hit_blue,
            "level": level,
            "prize": prize,
        }
        return f"双色球查询结果: {json.dumps(body, ensure_ascii=False)}"
