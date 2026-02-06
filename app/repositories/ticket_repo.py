from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.ticket import Ticket
from app.schemas.ticket import TicketCreate


class TicketRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: TicketCreate) -> Ticket:
        row = Ticket(**data.model_dump())
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return row

    def list_all(self) -> list[Ticket]:
        stmt = select(Ticket).order_by(Ticket.id.desc())
        return list(self.db.scalars(stmt).all())

    def find_wait_draw(self) -> list[Ticket]:
        stmt = select(Ticket).where(Ticket.status == "WAIT_DRAW").order_by(Ticket.id.asc())
        return list(self.db.scalars(stmt).all())

    def find_duplicate(self, issue: str, red_balls: str, blue_ball: str, image_hash: str) -> Ticket | None:
        stmt = select(Ticket).where(
            Ticket.issue == issue,
            Ticket.red_balls == red_balls,
            Ticket.blue_ball == blue_ball,
            Ticket.image_hash == image_hash,
        )
        return self.db.scalar(stmt)

    def update_result(self, ticket: Ticket, status: str, check_result: str) -> Ticket:
        ticket.status = status
        ticket.check_result = check_result
        self.db.commit()
        self.db.refresh(ticket)
        return ticket
