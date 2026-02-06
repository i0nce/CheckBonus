from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    issue: Mapped[str] = mapped_column(String(32), index=True)
    red_balls: Mapped[str] = mapped_column(String(64))
    blue_ball: Mapped[str] = mapped_column(String(8))
    bet_count: Mapped[int] = mapped_column(Integer, default=1)
    amount: Mapped[int] = mapped_column(Integer, default=2)
    ticket_no: Mapped[str | None] = mapped_column(String(64), nullable=True)
    purchase_time: Mapped[str | None] = mapped_column(String(64), nullable=True)
    source_image_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    image_hash: Mapped[str] = mapped_column(String(128), index=True)
    status: Mapped[str] = mapped_column(String(16), default="WAIT_DRAW", index=True)
    check_result: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
