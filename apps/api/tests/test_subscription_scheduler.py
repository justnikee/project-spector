from __future__ import annotations

from collections.abc import AsyncIterator
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest

from app.domain.models import (
    AlertSensitivity,
    DeliveryChannel,
    MissionMode,
    MissionSubscription,
    MissionType,
    SubscriptionStatus,
)
from app.services.mission_service import MissionService
from app.services.subscription_scheduler import SubscriptionScheduler


class _StubSubscriptionRepository:
    def __init__(self, subscriptions: list[MissionSubscription]) -> None:
        self._subscriptions = {subscription.id: subscription for subscription in subscriptions}

    async def list_subscriptions(self):
        return list(self._subscriptions.values())

    async def create_subscription(self, payload):
        subscription = MissionSubscription(**payload.model_dump())
        self._subscriptions[subscription.id] = subscription
        return subscription

    async def get_subscription(self, subscription_id):
        return self._subscriptions.get(subscription_id)

    async def update_subscription_status(self, subscription_id, status):
        subscription = self._subscriptions[subscription_id]
        updated = subscription.model_copy(update={"status": status})
        self._subscriptions[subscription_id] = updated
        return updated

    async def list_due_subscriptions(self, now, limit: int = 25):
        due = [
            subscription
            for subscription in self._subscriptions.values()
            if subscription.status == SubscriptionStatus.ACTIVE
            and subscription.schedule_enabled
            and subscription.next_run_at is not None
            and subscription.next_run_at <= now
        ]
        return due[:limit]

    async def update_schedule_tracking(self, subscription_id, *, last_triggered_at, next_run_at):
        subscription = self._subscriptions[subscription_id]
        updated = subscription.model_copy(
            update={
                "last_triggered_at": last_triggered_at,
                "next_run_at": next_run_at,
            }
        )
        self._subscriptions[subscription_id] = updated
        return updated


class _StubRunRepository:
    def __init__(self) -> None:
        self.runs = []

    async def create_run(self, run):
        self.runs.append(run)
        return run

    async def update_run_state(self, run_id, state, status):
        raise AssertionError("update_run_state should not be called during scheduler dispatch test")

    async def list_recent_runs(self, limit: int = 10):
        return []

    async def count_runs(self) -> int:
        return len(self.runs)


class _StubEventStore:
    async def append_event(self, event):
        return None

    async def get_recent_events(self, run_id):
        return []

    async def subscribe(self, run_id) -> AsyncIterator:
        if False:
            yield


class _StubWorkflow:
    async def execute(self, state):
        return state


@pytest.mark.asyncio
async def test_scheduler_dispatches_due_subscriptions_and_advances_schedule() -> None:
    now = datetime.now(timezone.utc)
    subscription = MissionSubscription(
        id=uuid4(),
        name="Daily market watch",
        mission_type=MissionType.TECHNICAL,
        surveillance_zone="Framework releases",
        trusted_sources=["https://github.com/releases"],
        schedule_enabled=True,
        schedule_cron="*/15 * * * *",
        schedule_timezone="UTC",
        default_mode=MissionMode.QUICK_GATHER,
        delivery_channels=[DeliveryChannel.DASHBOARD],
        alert_sensitivity=AlertSensitivity.MEDIUM,
        status=SubscriptionStatus.ACTIVE,
        next_run_at=now - timedelta(minutes=1),
    )
    repository = _StubSubscriptionRepository([subscription])
    run_repository = _StubRunRepository()
    service = MissionService(
        mission_repository=repository,
        run_repository=run_repository,
        event_store=_StubEventStore(),
        workflow=_StubWorkflow(),
    )
    scheduler = SubscriptionScheduler(service, poll_interval_seconds=1)

    dispatched = await scheduler.run_once()

    assert dispatched == 1
    assert len(run_repository.runs) == 1
    updated_subscription = await repository.get_subscription(subscription.id)
    assert updated_subscription is not None
    assert updated_subscription.last_triggered_at is not None
    assert updated_subscription.next_run_at is not None
    assert updated_subscription.next_run_at > now