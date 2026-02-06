import json

from sqlalchemy.orm import Session

from app.integrations.draw_source import DrawSourceAdapter
from app.integrations.notifier import FeishuNotifier
from app.repositories.draw_repo import DrawResultRepository
from app.repositories.ticket_repo import TicketRepository


class CheckService:
    def __init__(self, db: Session):
        self.db = db
        self.ticket_repo = TicketRepository(db)
        self.draw_repo = DrawResultRepository(db)
        self.draw_source = DrawSourceAdapter()
        self.notifier = FeishuNotifier()

    async def run_once(self) -> dict:
        waiting = self.ticket_repo.find_wait_draw()
        checked = 0

        for ticket in waiting:
            draw = self.draw_repo.get_by_issue(ticket.issue)
            if draw is None:
                payload = self.draw_source.fetch_by_issue(ticket.issue)
                if payload is None:
                    continue
                draw = self.draw_repo.upsert(
                    issue=payload["issue"],
                    red_balls=payload["red_balls"],
                    blue_ball=payload["blue_ball"],
                    draw_time=payload["draw_time"],
                    raw_payload=payload.get("raw_payload"),
                )

            result = self._check(ticket.red_balls, ticket.blue_ball, draw.red_balls, draw.blue_ball)
            saved = self.ticket_repo.update_result(ticket, "CHECKED", json.dumps(result, ensure_ascii=False))
            message = self.notifier.format_result_message(
                ticket_id=saved.id,
                issue=saved.issue,
                hit_red=result["hit_red"],
                hit_blue=result["hit_blue"],
                level=result["level"],
                prize=result["prize"],
            )
            await self.notifier.send_text(message)
            checked += 1

        return {"checked": checked, "waiting": len(waiting)}

    def _check(self, ticket_red: str, ticket_blue: str, draw_red: str, draw_blue: str) -> dict:
        t_red = set(int(x) for x in ticket_red.split(","))
        d_red = set(int(x) for x in draw_red.split(","))
        hit_red = len(t_red.intersection(d_red))
        hit_blue = int(ticket_blue) == int(draw_blue)

        level, prize = self._resolve_level(hit_red, hit_blue)
        return {
            "hit_red": hit_red,
            "hit_blue": hit_blue,
            "level": level,
            "prize": prize,
        }

    def _resolve_level(self, hit_red: int, hit_blue: bool) -> tuple[str, int]:
        # Fixed demo prize values in MVP for deterministic behavior.
        if hit_red == 6 and hit_blue:
            return "一等奖", 5000000
        if hit_red == 6 and not hit_blue:
            return "二等奖", 200000
        if hit_red == 5 and hit_blue:
            return "三等奖", 3000
        if (hit_red == 5 and not hit_blue) or (hit_red == 4 and hit_blue):
            return "四等奖", 200
        if (hit_red == 4 and not hit_blue) or (hit_red == 3 and hit_blue):
            return "五等奖", 10
        if hit_blue and hit_red <= 2:
            return "六等奖", 5
        return "未中奖", 0
