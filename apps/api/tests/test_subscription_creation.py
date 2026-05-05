from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

import pytest

from app.domain.models import DeliveryChannel, MissionSubscription, MissionSubscriptionCreate, MissionSubscriptionUpdate
from app.services.mission_service import MissionService


class _StubSubscriptionRepository:
    def __init__(self) -> None:
        self.subscription: MissionSubscription | None = None

    async def create_subscription(self, subscription: MissionSubscription) -> MissionSubscription:
        self.subscription = subscription
        return subscription

    async def list_subscriptions(self):
        return []

    async def get_subscription(self, subscription_id):
        return self.subscription

    async def update_subscription(self, subscription: MissionSubscription) -> MissionSubscription:
        self.subscription = subscription
        return subscription


class _StubRunRepository:
    async def create_run(self, run):
        return run


class _StubEventStore:
    async def append_event(self, event):
        return None


class _StubWorkflow:
    async def execute(self, state):
        return state


@pytest.mark.asyncio
async def test_create_subscription_sets_next_run_at_for_scheduled_subscription() -> None:
    repository = _StubSubscriptionRepository()
    service = MissionService(
        mission_repository=repository,
        run_repository=_StubRunRepository(),
        event_store=_StubEventStore(),
        workflow=_StubWorkflow(),
    )

    subscription = await service.create_subscription(
        MissionSubscriptionCreate(
            name="Daily export watch",
            mission_type="regulatory-monitoring",
            surveillance_zone="EU export compliance changes",
            trusted_sources=["https://eur-lex.europa.eu/"],
            schedule_enabled=True,
            schedule_cron="0 7 * * *",
            schedule_timezone="UTC",
        )
    )

    assert subscription.next_run_at is not None
    assert subscription.next_run_at.tzinfo is not None
    assert subscription.next_run_at > datetime.now(timezone.utc)


@pytest.mark.asyncio
async def test_update_subscription_recomputes_schedule_and_channels() -> None:
    repository = _StubSubscriptionRepository()
    repository.subscription = MissionSubscription(
        id=uuid4(),
        name="Daily export watch",
        mission_type="regulatory-monitoring",
        surveillance_zone="EU export compliance changes",
        trusted_sources=["https://eur-lex.europa.eu/"],
        delivery_channels=[DeliveryChannel.DASHBOARD],
    )
    service = MissionService(
        mission_repository=repository,
        run_repository=_StubRunRepository(),
        event_store=_StubEventStore(),
        workflow=_StubWorkflow(),
    )

    updated_subscription = await service.update_subscription(
        repository.subscription.id,
        MissionSubscriptionUpdate(
            surveillance_zone="EU export and customs updates",
            trusted_sources=[
                " https://eur-lex.europa.eu/ ",
                "https://trade.ec.europa.eu/",
                "https://trade.ec.europa.eu/",
            ],
            schedule_enabled=True,
            schedule_cron="0 9 * * 1-5",
            schedule_timezone="UTC",
            delivery_channels=[DeliveryChannel.DASHBOARD, DeliveryChannel.TELEGRAM],
        ),
    )

    assert updated_subscription.surveillance_zone == "EU export and customs updates"
    assert updated_subscription.trusted_sources == [
        "https://eur-lex.europa.eu/",
        "https://trade.ec.europa.eu/",
    ]
    assert updated_subscription.delivery_channels == [
        DeliveryChannel.DASHBOARD,
        DeliveryChannel.TELEGRAM,
    ]
    assert updated_subscription.next_run_at is not None