from __future__ import annotations

from collections.abc import AsyncIterator

import pytest
from starlette.requests import Request

from app.domain.models import DashboardOverview, MissionEvent
from app.services.mission_service import MissionService


class _StubSubscriptionRepository:
    async def list_subscriptions(self):
        return []


class _StubRunRepository:
    async def list_recent_runs(self, limit: int = 10):
        return []

    async def count_runs(self) -> int:
        return 0


class _StubEventStore:
    async def get_recent_events(self, run_id):
        return []

    async def subscribe(self, run_id) -> AsyncIterator[MissionEvent]:
        if False:
            yield


class _StubWorkflow:
    async def execute(self, state):
        return state


@pytest.mark.asyncio
async def test_dashboard_overview_without_subscriptions_returns_platform_fallback() -> None:
    service = MissionService(
        mission_repository=_StubSubscriptionRepository(),
        run_repository=_StubRunRepository(),
        event_store=_StubEventStore(),
        workflow=_StubWorkflow(),
    )

    overview = await service.get_dashboard_overview()

    assert isinstance(overview, DashboardOverview)
    assert overview.metrics[0].label == "Active subscriptions"
    assert overview.metrics[0].value == "0"
    assert overview.missionCards[0].title == "Specter persistence stack"