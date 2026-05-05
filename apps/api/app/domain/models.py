from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class MissionType(str, Enum):
    REGULATORY = "regulatory-monitoring"
    TECHNICAL = "technical-release-monitoring"


class MissionMode(str, Enum):
    QUICK_GATHER = "quick-gather"
    DEEP_MISSION = "deep-mission"


class SubscriptionStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    STOPPED = "stopped"


class AlertSensitivity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class DeliveryChannel(str, Enum):
    DASHBOARD = "dashboard"
    TELEGRAM = "telegram"
    WHATSAPP = "whatsapp"
    DISCORD = "discord"
    WEBHOOK = "webhook"
    EMAIL = "email"


class RunStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    VERIFYING = "verifying"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIALLY_VERIFIED = "partially-verified"


class MissionSubscriptionCreate(BaseModel):
    account_id: UUID | None = None
    owner_label: str | None = Field(default=None, max_length=120)
    name: str = Field(min_length=3, max_length=120)
    mission_type: MissionType
    surveillance_zone: str = Field(min_length=3, max_length=255)
    trusted_sources: list[str] = Field(default_factory=list)
    schedule_enabled: bool = False
    schedule_cron: str | None = None
    schedule_timezone: str = Field(default="UTC", min_length=2, max_length=64)
    default_mode: MissionMode = MissionMode.DEEP_MISSION
    delivery_channels: list[DeliveryChannel] = Field(
        default_factory=lambda: [DeliveryChannel.DASHBOARD]
    )
    alert_sensitivity: AlertSensitivity = AlertSensitivity.MEDIUM


class MissionSubscriptionUpdate(BaseModel):
    owner_label: str | None = Field(default=None, max_length=120)
    name: str | None = Field(default=None, min_length=3, max_length=120)
    mission_type: MissionType | None = None
    surveillance_zone: str | None = Field(default=None, min_length=3, max_length=255)
    trusted_sources: list[str] | None = None
    schedule_enabled: bool | None = None
    schedule_cron: str | None = None
    schedule_timezone: str | None = Field(default=None, min_length=2, max_length=64)
    default_mode: MissionMode | None = None
    delivery_channels: list[DeliveryChannel] | None = None
    alert_sensitivity: AlertSensitivity | None = None


class MissionSubscription(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    account_id: UUID | None = None
    owner_label: str | None = None
    name: str
    mission_type: MissionType
    surveillance_zone: str
    trusted_sources: list[str] = Field(default_factory=list)
    schedule_enabled: bool = False
    schedule_cron: str | None = None
    schedule_timezone: str = "UTC"
    default_mode: MissionMode = MissionMode.DEEP_MISSION
    delivery_channels: list[DeliveryChannel] = Field(
        default_factory=lambda: [DeliveryChannel.DASHBOARD]
    )
    alert_sensitivity: AlertSensitivity = AlertSensitivity.MEDIUM
    status: SubscriptionStatus = SubscriptionStatus.ACTIVE
    last_triggered_at: datetime | None = None
    next_run_at: datetime | None = None
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


MissionProfileCreate = MissionSubscriptionCreate
MissionProfile = MissionSubscription


class SourceRecord(BaseModel):
    title: str
    url: str
    trust_level: Literal["official", "technical", "secondary"]


class SwarmState(BaseModel):
    account_id: UUID | None = None
    subscription_id: UUID
    thread_id: UUID = Field(default_factory=uuid4)
    mission_type: MissionType
    surveillance_zone: str
    owner_label: str | None = None
    delivery_channels: list[DeliveryChannel] = Field(
        default_factory=lambda: [DeliveryChannel.DASHBOARD]
    )
    alert_sensitivity: AlertSensitivity = AlertSensitivity.MEDIUM
    subscription_status: SubscriptionStatus = SubscriptionStatus.ACTIVE
    source_candidates: list[SourceRecord] = Field(default_factory=list)
    accepted_sources: list[SourceRecord] = Field(default_factory=list)
    rejected_sources: list[SourceRecord] = Field(default_factory=list)
    extracted_claims: list[str] = Field(default_factory=list)
    contradiction_log: list[str] = Field(default_factory=list)
    evidence_links: list[str] = Field(default_factory=list)
    analyst_summary: str | None = None
    user_impact_assessment: str | None = None
    final_brief: str | None = None
    status: RunStatus = RunStatus.QUEUED
    updated_at: datetime = Field(default_factory=utc_now)


class MissionRun(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    subscription_id: UUID
    mode: MissionMode
    status: RunStatus = RunStatus.QUEUED
    state: SwarmState
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class MissionEvent(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    run_id: UUID
    node: str
    type: Literal["run.queued", "node.completed", "run.failed"]
    status: RunStatus
    message: str
    timestamp: datetime = Field(default_factory=utc_now)


class DashboardMetric(BaseModel):
    label: str
    value: str


class DashboardMissionCard(BaseModel):
    title: str
    status: RunStatus
    mode: MissionMode
    focus: str
    evidenceCount: int
    summary: str
    subscriptionId: UUID | None = None
    runId: UUID | None = None


class DashboardOverview(BaseModel):
    headline: str
    summary: str
    metrics: list[DashboardMetric]
    missionCards: list[DashboardMissionCard]
    latestRunId: UUID | None = None
    recentEvents: list[MissionEvent] = Field(default_factory=list)
