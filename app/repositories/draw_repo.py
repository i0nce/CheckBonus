from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.draw_result import DrawResult


class DrawResultRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_issue(self, issue: str) -> DrawResult | None:
        stmt = select(DrawResult).where(DrawResult.issue == issue)
        return self.db.scalar(stmt)

    def upsert(self, issue: str, red_balls: str, blue_ball: str, draw_time: str, raw_payload: str | None) -> DrawResult:
        row = self.get_by_issue(issue)
        if row is None:
            row = DrawResult(
                issue=issue,
                red_balls=red_balls,
                blue_ball=blue_ball,
                draw_time=draw_time,
                raw_payload=raw_payload,
            )
            self.db.add(row)
        else:
            row.red_balls = red_balls
            row.blue_ball = blue_ball
            row.draw_time = draw_time
            row.raw_payload = raw_payload
        self.db.commit()
        self.db.refresh(row)
        return row
