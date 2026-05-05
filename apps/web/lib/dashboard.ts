import type { DashboardOverview } from "@specter/schemas";

const fallbackOverview: DashboardOverview = {
  headline: "Command Center foundation is live.",
  summary:
    "The repository now has a typed FastAPI mission API, shared schema contracts, and a dashboard shell aligned to the Specter operating model.",
  metrics: [
    { label: "Mission profiles", value: "Ready" },
    { label: "Run contracts", value: "Typed" },
    { label: "Next target", value: "LangGraph" },
  ],
  missionCards: [
    {
      title: "ExportLens regulatory watch",
      status: "completed",
      mode: "deep-mission",
      focus: "EU battery regulation updates and compliance deltas",
      evidenceCount: 12,
      summary:
        "Primary regulatory sources are ready to anchor the first production mission flow.",
      runId: null,
    },
    {
      title: "Shadow tech monitor",
      status: "queued",
      mode: "quick-gather",
      focus: "GitHub releases, changelogs, and platform-level signals",
      evidenceCount: 4,
      summary:
        "The dashboard is prepared to surface technical ecosystem monitoring next.",
      runId: null,
    },
  ],
  latestRunId: null,
  recentEvents: [
    {
      id: "bootstrap-event",
      run_id: "bootstrap-run",
      node: "bootstrap",
      type: "node.completed",
      status: "completed",
      message:
        "The dashboard is ready to subscribe to live mission execution events.",
      timestamp: new Date(0).toISOString(),
    },
  ],
};

export async function getDashboardOverview(): Promise<DashboardOverview> {
  const apiUrl = process.env.NEXT_PUBLIC_SPECTER_API_URL;

  if (!apiUrl) {
    return fallbackOverview;
  }

  try {
    const response = await fetch(`${apiUrl}/dashboard/overview`, {
      next: { revalidate: 30 },
    });

    if (!response.ok) {
      return fallbackOverview;
    }

    return (await response.json()) as DashboardOverview;
  } catch {
    return fallbackOverview;
  }
}
