from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Sequence
from datetime import datetime, timezone
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from croniter import croniter

from starlette.requests import Request

from app.domain.models import (
    DashboardMetric,
    DashboardMissionCard,
    DashboardOverview,
    MissionEvent,
    MissionMode,
    MissionRun,
    MissionSubscription,
    MissionSubscriptionCreate,
    MissionSubscriptionUpdate,
    RunStatus,
    SubscriptionStatus,
)
from app.graph.workflow import MissionWorkflow, build_initial_graph_state, graph_state_to_swarm_state
from app.persistence.repositories import MissionRunRepository, MissionSubscriptionRepository
from app.services.redis_event_store import RedisMissionEventStore


class SubscriptionNotFoundError(Exception):
    pass


class SubscriptionInactiveError(Exception):
    pass


class InvalidScheduleError(Exception):
    pass


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class MissionService:
    def __init__(
        self,
        mission_repository: MissionSubscriptionRepository,
        run_repository: MissionRunRepository,
        event_store: RedisMissionEventStore,
        workflow: MissionWorkflow,
    ) -> None:
        self._mission_repository = mission_repository
        self._run_repository = run_repository
        self._event_store = event_store
        self._workflow = workflow

    async def list_subscriptions(self) -> Sequence[MissionSubscription]:
        return await self._mission_repository.list_subscriptions()

    async def get_subscription(self, subscription_id: UUID) -> MissionSubscription:
        subscription = await self._mission_repository.get_subscription(subscription_id)
        if subscription is None:
            raise SubscriptionNotFoundError()
        return subscription

    async def create_subscription(
        self, payload: MissionSubscriptionCreate
    ) -> MissionSubscription:
        next_run_at = self._compute_next_run_at(
            schedule_enabled=payload.schedule_enabled,
            schedule_cron=payload.schedule_cron,
            schedule_timezone=payload.schedule_timezone,
            reference_time=_utc_now(),
        )
        subscription = MissionSubscription(
            **payload.model_dump(),
            next_run_at=next_run_at,
        )
        return await self._mission_repository.create_subscription(subscription)

    async def update_subscription(
        self, subscription_id: UUID, payload: MissionSubscriptionUpdate
    ) -> MissionSubscription:
        existing_subscription = await self._mission_repository.get_subscription(subscription_id)
        if existing_subscription is None:
            raise SubscriptionNotFoundError()

        merged_data = {
            **existing_subscription.model_dump(),
            **payload.model_dump(exclude_unset=True),
        }
        merged_data["trusted_sources"] = self._normalize_trusted_sources(merged_data["trusted_sources"])
        merged_data["updated_at"] = _utc_now()

        if merged_data["status"] == SubscriptionStatus.ACTIVE and merged_data["schedule_enabled"]:
            merged_data["next_run_at"] = self._compute_next_run_at(
                schedule_enabled=merged_data["schedule_enabled"],
                schedule_cron=merged_data["schedule_cron"],
                schedule_timezone=merged_data["schedule_timezone"],
                reference_time=_utc_now(),
            )
        else:
            merged_data["next_run_at"] = None

        updated_subscription = MissionSubscription.model_validate(merged_data)
        try:
            return await self._mission_repository.update_subscription(updated_subscription)
        except KeyError as exc:
            raise SubscriptionNotFoundError() from exc

    async def pause_subscription(self, subscription_id: UUID) -> MissionSubscription:
        return await self._set_subscription_status(subscription_id, SubscriptionStatus.PAUSED)

    async def resume_subscription(self, subscription_id: UUID) -> MissionSubscription:
        subscription = await self._set_subscription_status(subscription_id, SubscriptionStatus.ACTIVE)
        next_run_at = self._compute_next_run_at(
            schedule_enabled=subscription.schedule_enabled,
            schedule_cron=subscription.schedule_cron,
            schedule_timezone=subscription.schedule_timezone,
            reference_time=_utc_now(),
        )
        await self._mission_repository.update_schedule_tracking(
            subscription.id,
            last_triggered_at=subscription.last_triggered_at,
            next_run_at=next_run_at,
        )
        return await self._mission_repository.get_subscription(subscription.id) or subscription

    async def stop_subscription(self, subscription_id: UUID) -> MissionSubscription:
        subscription = await self._set_subscription_status(subscription_id, SubscriptionStatus.STOPPED)
        await self._mission_repository.update_schedule_tracking(
            subscription.id,
            last_triggered_at=subscription.last_triggered_at,
            next_run_at=None,
        )
        return await self._mission_repository.get_subscription(subscription.id) or subscription

    async def start_run(self, subscription_id: UUID, mode: MissionMode) -> MissionRun:
        subscription = await self._mission_repository.get_subscription(subscription_id)
        if subscription is None:
            raise SubscriptionNotFoundError()
        if subscription.status != SubscriptionStatus.ACTIVE:
            raise SubscriptionInactiveError(subscription.status.value)

        return await self._queue_run(subscription, mode)

    async def run_due_subscriptions(self, limit: int = 25) -> int:
        now = _utc_now()
        due_subscriptions = await self._mission_repository.list_due_subscriptions(now, limit=limit)
        dispatched = 0

        for subscription in due_subscriptions:
            next_run_at = self._compute_next_run_at(
                schedule_enabled=subscription.schedule_enabled,
                schedule_cron=subscription.schedule_cron,
                schedule_timezone=subscription.schedule_timezone,
                reference_time=now,
            )
            try:
                await self._queue_run(subscription, subscription.default_mode)
                await self._mission_repository.update_schedule_tracking(
                    subscription.id,
                    last_triggered_at=now,
                    next_run_at=next_run_at,
                )
                dispatched += 1
            except SubscriptionInactiveError:
                continue

        return dispatched

    async def _queue_run(self, subscription: MissionSubscription, mode: MissionMode) -> MissionRun:
        if subscription.status != SubscriptionStatus.ACTIVE:
            raise SubscriptionInactiveError(subscription.status.value)

        initial_graph_state = build_initial_graph_state(subscription, mode)
        run = MissionRun(
            subscription_id=subscription.id,
            mode=mode,
            status=RunStatus.QUEUED,
            state=graph_state_to_swarm_state(initial_graph_state),
        )
        created_run = await self._run_repository.create_run(run)
        await self._event_store.append_event(
            MissionEvent(
                run_id=created_run.id,
                node="queue",
                type="run.queued",
                status=RunStatus.QUEUED,
                message=f"Subscription '{subscription.name}' queued for execution.",
            )
        )

        execution_state = build_initial_graph_state(subscription, mode, run_id=created_run.id)
        asyncio.create_task(self._execute_run(execution_state))
        return created_run

    async def get_dashboard_overview(self) -> DashboardOverview:
        subscriptions = await self._mission_repository.list_subscriptions()
        latest_runs = await self._run_repository.list_recent_runs(limit=max(len(subscriptions), 6))
        total_runs = await self._run_repository.count_runs()

        latest_run_by_subscription: dict[UUID, MissionRun] = {}
        for run in latest_runs:
            latest_run_by_subscription.setdefault(run.subscription_id, run)

        active_subscription_count = sum(
            1 for subscription in subscriptions if subscription.status == SubscriptionStatus.ACTIVE
        )

        mission_cards = [
            DashboardMissionCard(
                title=subscription.name,
                status=(
                    latest_run_by_subscription[subscription.id].status
                    if subscription.id in latest_run_by_subscription
                    else RunStatus.QUEUED
                ),
                mode=(
                    latest_run_by_subscription[subscription.id].mode
                    if subscription.id in latest_run_by_subscription
                    else MissionMode.QUICK_GATHER
                ),
                focus=subscription.surveillance_zone,
                evidenceCount=(
                    len(latest_run_by_subscription[subscription.id].state.evidence_links)
                    if subscription.id in latest_run_by_subscription
                    else 0
                ),
                summary=(
                    latest_run_by_subscription[subscription.id].state.final_brief
                    or "Subscription created and awaiting first execution."
                    if subscription.id in latest_run_by_subscription
                    else "Subscription created and awaiting first execution."
                ),
                subscriptionId=subscription.id,
                runId=(
                    latest_run_by_subscription[subscription.id].id
                    if subscription.id in latest_run_by_subscription
                    else None
                ),
            )
            for subscription in subscriptions
        ]

        latest_run = latest_runs[0] if latest_runs else None
        recent_events = (
            await self._event_store.get_recent_events(latest_run.id) if latest_run is not None else []
        )

        if not mission_cards:
            mission_cards = [
                DashboardMissionCard(
                    title="Specter persistence stack",
                    status=RunStatus.COMPLETED,
                    mode=MissionMode.DEEP_MISSION,
                    focus="Postgres subscription storage, Redis event streams, and LangGraph execution",
                    evidenceCount=5,
                    summary=(
                        "The backend now persists subscriptions in Postgres, stores mission events in Redis, "
                        "and executes the first typed LangGraph workflow."
                    ),
                )
            ]

        return DashboardOverview(
            headline="Command Center subscription runtime is live.",
            summary=(
                "Recurring mission subscriptions and runs now persist to Postgres, live execution events stream "
                "through Redis, and the first LangGraph subscription workflow is wired into the API."
            ),
            metrics=[
                DashboardMetric(label="Active subscriptions", value=str(active_subscription_count)),
                DashboardMetric(label="Mission runs", value=str(total_runs)),
                DashboardMetric(label="Workflow", value="LangGraph"),
            ],
            missionCards=mission_cards,
            latestRunId=latest_run.id if latest_run is not None else None,
            recentEvents=recent_events,
        )

    async def _set_subscription_status(
        self, subscription_id: UUID, status: SubscriptionStatus
    ) -> MissionSubscription:
        try:
            return await self._mission_repository.update_subscription_status(subscription_id, status)
        except KeyError as exc:
            raise SubscriptionNotFoundError() from exc

    @staticmethod
    def _compute_next_run_at(
        *,
        schedule_enabled: bool,
        schedule_cron: str | None,
        schedule_timezone: str,
        reference_time: datetime,
    ) -> datetime | None:
        if not schedule_enabled:
            return None
        if not schedule_cron:
            raise InvalidScheduleError("Scheduled subscriptions require a cron expression.")

        if schedule_timezone.upper() in {"UTC", "ETC/UTC", "Z"}:
            schedule_tz = timezone.utc
        else:
            try:
                schedule_tz = ZoneInfo(schedule_timezone)
            except ZoneInfoNotFoundError as exc:
                raise InvalidScheduleError(f"Unknown schedule timezone: {schedule_timezone}") from exc

        localized_reference = reference_time.astimezone(schedule_tz)
        if not croniter.is_valid(schedule_cron):
            raise InvalidScheduleError(f"Invalid cron expression: {schedule_cron}")
        next_local = croniter(schedule_cron, localized_reference).get_next(datetime)
        return next_local.astimezone(timezone.utc)

    @staticmethod
    def _normalize_trusted_sources(sources: list[str]) -> list[str]:
        normalized_sources: list[str] = []
        seen_sources: set[str] = set()
        for source in sources:
            normalized_source = source.strip()
            if not normalized_source or normalized_source in seen_sources:
                continue
            seen_sources.add(normalized_source)
            normalized_sources.append(normalized_source)
        return normalized_sources

    async def stream_run_events(
        self, run_id: UUID, request: Request
    ) -> AsyncIterator[MissionEvent]:
        seen_event_ids: set[UUID] = set()
        recent_events = await self._event_store.get_recent_events(run_id)
        for event in recent_events:
            seen_event_ids.add(event.id)
            yield event

        async for event in self._event_store.subscribe(run_id):
            if await request.is_disconnected():
                break
            if event.id in seen_event_ids:
                continue
            seen_event_ids.add(event.id)
            yield event

    async def _execute_run(self, graph_state: dict[str, object]) -> None:
        try:
            await self._workflow.execute(graph_state)
        except Exception as exc:
            run_id = UUID(str(graph_state["run_id"]))
            failed_state = graph_state_to_swarm_state(
                {
                    **graph_state,
                    "status": RunStatus.FAILED.value,
                    "final_brief": "Mission execution failed before a final brief could be completed.",
                    "analyst_summary": str(exc),
                }
            )
            await self._run_repository.update_run_state(run_id, failed_state, RunStatus.FAILED)
            await self._event_store.append_event(
                MissionEvent(
                    run_id=run_id,
                    node="workflow",
                    type="run.failed",
                    status=RunStatus.FAILED,
                    message=f"Mission execution failed: {exc}",
                )
            )
