import json
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from starlette.responses import StreamingResponse

from app.dependencies import get_mission_service
from app.domain.models import (
    MissionMode,
    MissionRun,
    MissionSubscription,
    MissionSubscriptionCreate,
    MissionSubscriptionUpdate,
)
from app.services.mission_service import InvalidScheduleError, MissionService, SubscriptionInactiveError, SubscriptionNotFoundError

router = APIRouter(prefix="/missions", tags=["missions"])


class MissionRunRequest(BaseModel):
    mode: MissionMode = MissionMode.QUICK_GATHER


@router.get("", response_model=list[MissionSubscription])
async def list_missions(
    mission_service: MissionService = Depends(get_mission_service),
) -> list[MissionSubscription]:
    return list(await mission_service.list_subscriptions())


@router.get("/{mission_id}", response_model=MissionSubscription)
async def get_mission(
    mission_id: UUID,
    mission_service: MissionService = Depends(get_mission_service),
) -> MissionSubscription:
    try:
        return await mission_service.get_subscription(mission_id)
    except SubscriptionNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subscription not found") from exc


@router.post("", response_model=MissionSubscription, status_code=status.HTTP_201_CREATED)
async def create_mission(
    payload: MissionSubscriptionCreate,
    mission_service: MissionService = Depends(get_mission_service),
) -> MissionSubscription:
    try:
        return await mission_service.create_subscription(payload)
    except InvalidScheduleError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.patch("/{mission_id}", response_model=MissionSubscription)
async def update_mission(
    mission_id: UUID,
    payload: MissionSubscriptionUpdate,
    mission_service: MissionService = Depends(get_mission_service),
) -> MissionSubscription:
    try:
        return await mission_service.update_subscription(mission_id, payload)
    except SubscriptionNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subscription not found") from exc
    except InvalidScheduleError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.post("/{mission_id}/runs", response_model=MissionRun, status_code=status.HTTP_201_CREATED)
async def start_mission_run(
    mission_id: UUID,
    payload: MissionRunRequest,
    mission_service: MissionService = Depends(get_mission_service),
) -> MissionRun:
    try:
        return await mission_service.start_run(mission_id, payload.mode)
    except SubscriptionNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscription not found",
        ) from exc
    except SubscriptionInactiveError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Subscription is not runnable while {exc}",
        ) from exc


@router.post("/{mission_id}/pause", response_model=MissionSubscription)
async def pause_mission(
    mission_id: UUID,
    mission_service: MissionService = Depends(get_mission_service),
) -> MissionSubscription:
    try:
        return await mission_service.pause_subscription(mission_id)
    except SubscriptionNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subscription not found") from exc


@router.post("/{mission_id}/resume", response_model=MissionSubscription)
async def resume_mission(
    mission_id: UUID,
    mission_service: MissionService = Depends(get_mission_service),
) -> MissionSubscription:
    try:
        return await mission_service.resume_subscription(mission_id)
    except SubscriptionNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subscription not found") from exc


@router.post("/{mission_id}/stop", response_model=MissionSubscription)
async def stop_mission(
    mission_id: UUID,
    mission_service: MissionService = Depends(get_mission_service),
) -> MissionSubscription:
    try:
        return await mission_service.stop_subscription(mission_id)
    except SubscriptionNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subscription not found") from exc


@router.get("/runs/{run_id}/events")
async def stream_mission_events(
    run_id: UUID,
    request: Request,
    mission_service: MissionService = Depends(get_mission_service),
) -> StreamingResponse:
    async def event_generator():
        async for event in mission_service.stream_run_events(run_id, request):
            yield f"data: {json.dumps(event.model_dump(mode='json'))}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"},
    )
