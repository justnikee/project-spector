from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import and_, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.domain.models import MissionRun, MissionSubscription, RunStatus, SubscriptionStatus, SwarmState
from app.persistence.tables import MissionRunRecord, MissionSubscriptionRecord


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class MissionSubscriptionRepository:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory

    async def list_subscriptions(self) -> Sequence[MissionSubscription]:
        async with self._session_factory() as session:
            result = await session.execute(
                select(MissionSubscriptionRecord).order_by(desc(MissionSubscriptionRecord.created_at))
            )
            return [self._to_model(record) for record in result.scalars().all()]

    async def create_subscription(
        self, subscription: MissionSubscription
    ) -> MissionSubscription:
        record = MissionSubscriptionRecord(
            id=str(subscription.id),
            account_id=str(subscription.account_id) if subscription.account_id else None,
            owner_label=subscription.owner_label,
            name=subscription.name,
            mission_type=subscription.mission_type.value,
            surveillance_zone=subscription.surveillance_zone,
            trusted_sources=subscription.trusted_sources,
            schedule_enabled=subscription.schedule_enabled,
            schedule_cron=subscription.schedule_cron,
            schedule_timezone=subscription.schedule_timezone,
            default_mode=subscription.default_mode.value,
            delivery_channels=[channel.value for channel in subscription.delivery_channels],
            alert_sensitivity=subscription.alert_sensitivity.value,
            status=subscription.status.value,
            last_triggered_at=subscription.last_triggered_at,
            next_run_at=subscription.next_run_at,
            created_at=subscription.created_at,
            updated_at=subscription.updated_at,
        )
        async with self._session_factory() as session:
            session.add(record)
            await session.commit()
        return subscription

    async def get_subscription(self, subscription_id: UUID) -> MissionSubscription | None:
        async with self._session_factory() as session:
            record = await session.get(MissionSubscriptionRecord, str(subscription_id))
            return self._to_model(record) if record is not None else None

    async def update_subscription(self, subscription: MissionSubscription) -> MissionSubscription:
        async with self._session_factory() as session:
            record = await session.get(MissionSubscriptionRecord, str(subscription.id))
            if record is None:
                raise KeyError(subscription.id)
            record.account_id = str(subscription.account_id) if subscription.account_id else None
            record.owner_label = subscription.owner_label
            record.name = subscription.name
            record.mission_type = subscription.mission_type.value
            record.surveillance_zone = subscription.surveillance_zone
            record.trusted_sources = subscription.trusted_sources
            record.schedule_enabled = subscription.schedule_enabled
            record.schedule_cron = subscription.schedule_cron
            record.schedule_timezone = subscription.schedule_timezone
            record.default_mode = subscription.default_mode.value
            record.delivery_channels = [channel.value for channel in subscription.delivery_channels]
            record.alert_sensitivity = subscription.alert_sensitivity.value
            record.status = subscription.status.value
            record.last_triggered_at = subscription.last_triggered_at
            record.next_run_at = subscription.next_run_at
            record.updated_at = subscription.updated_at
            await session.commit()
            await session.refresh(record)
            return self._to_model(record)

    async def update_subscription_status(
        self, subscription_id: UUID, status: SubscriptionStatus
    ) -> MissionSubscription:
        async with self._session_factory() as session:
            record = await session.get(MissionSubscriptionRecord, str(subscription_id))
            if record is None:
                raise KeyError(subscription_id)
            record.status = status.value
            record.updated_at = _utc_now()
            await session.commit()
            await session.refresh(record)
            return self._to_model(record)

    async def list_due_subscriptions(
        self, now: datetime, limit: int = 25
    ) -> Sequence[MissionSubscription]:
        async with self._session_factory() as session:
            result = await session.execute(
                select(MissionSubscriptionRecord)
                .where(
                    and_(
                        MissionSubscriptionRecord.status == SubscriptionStatus.ACTIVE.value,
                        MissionSubscriptionRecord.schedule_enabled.is_(True),
                        MissionSubscriptionRecord.schedule_cron.is_not(None),
                        MissionSubscriptionRecord.next_run_at.is_not(None),
                        MissionSubscriptionRecord.next_run_at <= now,
                    )
                )
                .order_by(MissionSubscriptionRecord.next_run_at.asc(), MissionSubscriptionRecord.created_at.asc())
                .limit(limit)
            )
            return [self._to_model(record) for record in result.scalars().all()]

    async def update_schedule_tracking(
        self,
        subscription_id: UUID,
        *,
        last_triggered_at: datetime | None,
        next_run_at: datetime | None,
    ) -> MissionSubscription:
        async with self._session_factory() as session:
            record = await session.get(MissionSubscriptionRecord, str(subscription_id))
            if record is None:
                raise KeyError(subscription_id)
            record.last_triggered_at = last_triggered_at
            record.next_run_at = next_run_at
            record.updated_at = _utc_now()
            await session.commit()
            await session.refresh(record)
            return self._to_model(record)

    @staticmethod
    def _to_model(record: MissionSubscriptionRecord) -> MissionSubscription:
        return MissionSubscription.model_validate(
            {
                "id": record.id,
                "account_id": record.account_id,
                "owner_label": record.owner_label,
                "name": record.name,
                "mission_type": record.mission_type,
                "surveillance_zone": record.surveillance_zone,
                "trusted_sources": record.trusted_sources,
                "schedule_enabled": record.schedule_enabled,
                "schedule_cron": record.schedule_cron,
                "schedule_timezone": record.schedule_timezone,
                "default_mode": record.default_mode,
                "delivery_channels": record.delivery_channels,
                "alert_sensitivity": record.alert_sensitivity,
                "status": record.status,
                "last_triggered_at": record.last_triggered_at,
                "next_run_at": record.next_run_at,
                "created_at": record.created_at,
                "updated_at": record.updated_at,
            }
        )


class MissionRunRepository:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory

    async def create_run(self, run: MissionRun) -> MissionRun:
        record = MissionRunRecord(
            id=str(run.id),
            subscription_id=str(run.subscription_id),
            mode=run.mode.value,
            status=run.status.value,
            state=run.state.model_dump(mode="json"),
            created_at=run.created_at,
            updated_at=run.updated_at,
        )
        async with self._session_factory() as session:
            session.add(record)
            await session.commit()
        return run

    async def update_run_state(self, run_id: UUID, state: SwarmState, status: RunStatus) -> MissionRun:
        async with self._session_factory() as session:
            record = await session.get(MissionRunRecord, str(run_id))
            if record is None:
                raise KeyError(run_id)
            record.state = state.model_dump(mode="json")
            record.status = status.value
            record.updated_at = _utc_now()
            await session.commit()
            await session.refresh(record)
            return self._to_model(record)

    async def list_recent_runs(self, limit: int = 10) -> list[MissionRun]:
        async with self._session_factory() as session:
            result = await session.execute(
                select(MissionRunRecord)
                .order_by(desc(MissionRunRecord.updated_at), desc(MissionRunRecord.created_at))
                .limit(limit)
            )
            return [self._to_model(record) for record in result.scalars().all()]

    async def count_runs(self) -> int:
        async with self._session_factory() as session:
            result = await session.execute(select(func.count()).select_from(MissionRunRecord))
            return int(result.scalar_one())

    @staticmethod
    def _to_model(record: MissionRunRecord) -> MissionRun:
        return MissionRun.model_validate(
            {
                "id": record.id,
                "subscription_id": record.subscription_id,
                "mode": record.mode,
                "status": record.status,
                "state": record.state,
                "created_at": record.created_at,
                "updated_at": record.updated_at,
            }
        )