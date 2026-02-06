from fastapi import APIRouter

from app.api.v1.routes_feishu import router as feishu_router
from app.api.v1.routes_health import router as health_router
from app.api.v1.routes_jobs import router as jobs_router
from app.api.v1.routes_ticket import router as ticket_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(feishu_router)
api_router.include_router(ticket_router)
api_router.include_router(jobs_router)
