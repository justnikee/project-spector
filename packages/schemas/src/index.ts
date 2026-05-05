export type MissionType =
  | "regulatory-monitoring"
  | "technical-release-monitoring";
export type MissionMode = "quick-gather" | "deep-mission";
export type SubscriptionStatus = "active" | "paused" | "stopped";
export type AlertSensitivity = "low" | "medium" | "high";
export type DeliveryChannel =
  | "dashboard"
  | "telegram"
  | "whatsapp"
  | "discord"
  | "webhook"
  | "email";
export type RunStatus =
  | "queued"
  | "running"
  | "verifying"
  | "completed"
  | "failed"
  | "partially-verified";

export interface MissionSubscriptionCreate {
  account_id?: string | null;
  owner_label?: string | null;
  name: string;
  mission_type: MissionType;
  surveillance_zone: string;
  trusted_sources: string[];
  schedule_enabled: boolean;
  schedule_cron: string | null;
  schedule_timezone?: string;
  delivery_channels?: DeliveryChannel[];
  alert_sensitivity?: AlertSensitivity;
  default_mode?: MissionMode;
}

export interface MissionSubscriptionUpdate {
  owner_label?: string | null;
  name?: string | null;
  mission_type?: MissionType | null;
  surveillance_zone?: string | null;
  trusted_sources?: string[] | null;
  schedule_enabled?: boolean | null;
  schedule_cron?: string | null;
  schedule_timezone?: string | null;
  delivery_channels?: DeliveryChannel[] | null;
  alert_sensitivity?: AlertSensitivity | null;
  default_mode?: MissionMode | null;
}

export interface MissionSubscription {
  id: string;
  account_id?: string | null;
  owner_label?: string | null;
  name: string;
  mission_type: MissionType;
  surveillance_zone: string;
  trusted_sources: string[];
  schedule_enabled: boolean;
  schedule_cron: string | null;
  schedule_timezone: string;
  default_mode: MissionMode;
  delivery_channels: DeliveryChannel[];
  alert_sensitivity: AlertSensitivity;
  status: SubscriptionStatus;
  last_triggered_at?: string | null;
  next_run_at?: string | null;
  created_at: string;
  updated_at: string;
}

export type MissionProfile = MissionSubscription;

export interface DashboardMissionCard {
  title: string;
  status: RunStatus;
  mode: MissionMode;
  focus: string;
  evidenceCount: number;
  summary: string;
  subscriptionId?: string | null;
  runId?: string | null;
}

export interface MissionEvent {
  id: string;
  run_id: string;
  node: string;
  type: "run.queued" | "node.completed" | "run.failed";
  status: RunStatus;
  message: string;
  timestamp: string;
}

export interface DashboardOverview {
  headline: string;
  summary: string;
  metrics: Array<{
    label: string;
    value: string;
  }>;
  missionCards: DashboardMissionCard[];
  latestRunId?: string | null;
  recentEvents: MissionEvent[];
}
