import hashlib

from app.schemas.ticket import TicketCreate


class OcrAdapter:
    def parse_ssq_ticket(self, image_key: str, image_bytes: bytes | None = None) -> TicketCreate:
        # MVP: mock parser. Replace with remote OCR + parser in production.
        seed = image_key or "default"
        if image_bytes:
            digest = hashlib.sha256(image_bytes).hexdigest()
        else:
            digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()
        red = ["01", "08", "14", "22", "26", "31"]
        blue = "09"
        issue = "2026001"
        return TicketCreate(
            issue=issue,
            red_balls=",".join(red),
            blue_ball=blue,
            bet_count=1,
            amount=2,
            ticket_no=digest[:12],
            purchase_time="",
            source_image_url=f"feishu://{image_key}" if image_key else "",
            image_hash=digest,
        )
