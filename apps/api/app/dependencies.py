from fastapi import Request

from app.services.mission_service import MissionService


def get_mission_service(request: Request) -> MissionService:
    return request.app.state.mission_service