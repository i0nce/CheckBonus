from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.check_service import CheckService

router = APIRouter(prefix="/api/v1/jobs", tags=["jobs"])


@router.post("/check-now")
async def check_now(db: Session = Depends(get_db)) -> dict:
    service = CheckService(db)
    return await service.run_once()
