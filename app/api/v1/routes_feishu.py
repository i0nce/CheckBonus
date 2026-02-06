import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.integrations.feishu_client import FeishuClient
from app.repositories.event_repo import ProcessedEventRepository
from app.schemas.feishu import FeishuEventIn
from app.services.ticket_service import TicketService

router = APIRouter(prefix="/api/v1/feishu", tags=["feishu"])


@router.post("/events")
def feishu_events(payload: FeishuEventIn, db: Session = Depends(get_db)) -> dict:
    _verify_token(payload)

    # URL verification
    if payload.type == "url_verification" and payload.challenge:
        return {"challenge": payload.challenge}

    event_id = _extract_event_id(payload)
    if event_id:
        event_repo = ProcessedEventRepository(db)
        if event_repo.exists(event_id):
            return {"ok": True, "message": "ignored: duplicate event", "event_id": event_id}

    image_key = _extract_image_key(payload)

    if not image_key:
        return {"ok": True, "message": "ignored: no image_key"}

    service = TicketService(db)
    feishu_client = FeishuClient()
    image_bytes = feishu_client.download_image(image_key)
    ticket = service.create_from_image_key(image_key=image_key, image_bytes=image_bytes)
    if event_id:
        ProcessedEventRepository(db).create(event_id)
    return {"ok": True, "ticket_id": ticket.id, "status": ticket.status, "image_downloaded": bool(image_bytes)}


def _verify_token(payload: FeishuEventIn) -> None:
    expected = settings.feishu_verification_token
    if not expected:
        return
    provided = str(payload.token or "")
    if provided != expected:
        raise HTTPException(status_code=401, detail="invalid feishu verification token")


def _extract_event_id(payload: FeishuEventIn) -> str:
    if payload.header and isinstance(payload.header, dict):
        v = payload.header.get("event_id")
        if v:
            return str(v)
    if payload.event and isinstance(payload.event, dict):
        v = payload.event.get("event_id")
        if v:
            return str(v)
    return ""


def _extract_image_key(payload: FeishuEventIn) -> str:
    if payload.event is None or not isinstance(payload.event, dict):
        return ""

    direct = payload.event.get("image_key")
    if direct:
        return str(direct)

    message = payload.event.get("message")
    if not isinstance(message, dict):
        return ""
    if message.get("message_type") != "image":
        return ""

    content = message.get("content", "")
    if not content:
        return ""
    if isinstance(content, dict):
        v = content.get("image_key")
        return str(v) if v else ""

    try:
        parsed = json.loads(str(content))
    except ValueError:
        return ""
    v = parsed.get("image_key")
    return str(v) if v else ""
