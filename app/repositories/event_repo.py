from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.processed_event import ProcessedEvent


class ProcessedEventRepository:
    def __init__(self, db: Session):
        self.db = db

    def exists(self, event_id: str) -> bool:
        stmt = select(ProcessedEvent.id).where(ProcessedEvent.event_id == event_id)
        return self.db.scalar(stmt) is not None

    def create(self, event_id: str) -> ProcessedEvent:
        row = ProcessedEvent(event_id=event_id)
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row
