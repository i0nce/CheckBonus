from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.core.config import settings
from app.db.session import SessionLocal
from app.services.check_service import CheckService

scheduler = AsyncIOScheduler()


async def _job_check_draw():
    db = SessionLocal()
    try:
        service = CheckService(db)
        await service.run_once()
    finally:
        db.close()


def start_scheduler() -> None:
    if not settings.scheduler_enabled:
        return

    if scheduler.running:
        return

    scheduler.add_job(_job_check_draw, "interval", minutes=settings.check_interval_minutes, id="check_draw")
    scheduler.start()


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
