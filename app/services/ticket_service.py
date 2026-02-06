from sqlalchemy.orm import Session

from app.integrations.ocr import OcrAdapter
from app.repositories.ticket_repo import TicketRepository
from app.schemas.ticket import TicketCreate, TicketOut


class TicketService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = TicketRepository(db)
        self.ocr = OcrAdapter()

    def create_manual(self, data: TicketCreate) -> TicketOut:
        self._validate_ssq_fields(data.red_balls, data.blue_ball)
        dup = self.repo.find_duplicate(data.issue, data.red_balls, data.blue_ball, data.image_hash)
        if dup:
            return TicketOut.model_validate(dup)
        row = self.repo.create(data)
        return TicketOut.model_validate(row)

    def create_from_image_key(self, image_key: str, image_bytes: bytes | None = None) -> TicketOut:
        parsed = self.ocr.parse_ssq_ticket(image_key=image_key, image_bytes=image_bytes)
        self._validate_ssq_fields(parsed.red_balls, parsed.blue_ball)
        dup = self.repo.find_duplicate(parsed.issue, parsed.red_balls, parsed.blue_ball, parsed.image_hash)
        if dup:
            return TicketOut.model_validate(dup)
        row = self.repo.create(parsed)
        return TicketOut.model_validate(row)

    def list_tickets(self) -> list[TicketOut]:
        return [TicketOut.model_validate(x) for x in self.repo.list_all()]

    def _validate_ssq_fields(self, red_balls: str, blue_ball: str) -> None:
        reds = red_balls.split(",")
        if len(reds) != 6:
            raise ValueError("red_balls must contain exactly 6 numbers")

        normalized = []
        for item in reds:
            v = int(item)
            if v < 1 or v > 33:
                raise ValueError("red ball must be in [1,33]")
            normalized.append(v)

        if len(set(normalized)) != 6:
            raise ValueError("red balls must be unique")

        b = int(blue_ball)
        if b < 1 or b > 16:
            raise ValueError("blue ball must be in [1,16]")
