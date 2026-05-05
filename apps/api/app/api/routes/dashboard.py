from fastapi import APIRouter, Depends

from app.dependencies import get_mission_service
from app.domain.models import DashboardOverview
from app.services.mission_service import MissionService

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/overview", response_model=DashboardOverview)
async def get_dashboard_overview(
    mission_service: MissionService = Depends(get_mission_service),
) -> DashboardOverview:
    return await mission_service.get_dashboard_overview()