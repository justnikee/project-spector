import type { DashboardMissionCard } from "@specter/schemas";

import { LiveMissionFeed } from "../components/live-mission-feed";
import { getDashboardOverview } from "../lib/dashboard";

const statusTone: Record<DashboardMissionCard["status"], string> = {
  queued: "text-alert",
  running: "text-signal",
  verifying: "text-signal",
  completed: "text-green-300",
  failed: "text-critical",
  "partially-verified": "text-alert",
};

export default async function HomePage() {
  const overview = await getDashboardOverview();

  return (
    <main className="mx-auto flex min-h-screen w-full max-w-7xl flex-col gap-8 px-6 py-10 lg:px-10">
      <section className="grid gap-6 lg:grid-cols-[1.6fr_1fr]">
        <div className="rounded-3xl border border-white/10 bg-panel/80 p-8 shadow-signal backdrop-blur">
          <div className="mb-6 flex items-start justify-between gap-4">
            <div>
              <p className="text-sm uppercase tracking-[0.28em] text-signal/80">
                Project Specter
              </p>
              <h1 className="mt-3 max-w-3xl text-4xl font-semibold tracking-tight text-white">
                {overview.headline}
              </h1>
            </div>
            <div className="rounded-full border border-signal/30 bg-signal/10 px-4 py-2 text-sm text-signal">
              Phase 1 scaffold
            </div>
          </div>
          <p className="max-w-3xl text-base leading-7 text-slate-300">
            {overview.summary}
          </p>
          <div className="mt-8 grid gap-4 sm:grid-cols-3">
            {overview.metrics.map((metric) => (
              <Metric
                key={metric.label}
                label={metric.label}
                value={metric.value}
              />
            ))}
          </div>
        </div>

        <div className="space-y-6">
          <LiveMissionFeed
            initialEvents={overview.recentEvents}
            latestRunId={overview.latestRunId}
          />

          <div className="rounded-3xl border border-white/10 bg-black/20 p-6 backdrop-blur">
            <p className="text-sm uppercase tracking-[0.24em] text-slate-400">
              Immediate next moves
            </p>
            <ul className="mt-5 space-y-4 text-sm leading-6 text-slate-200">
              <li>
                Add real Tavily and Exa retrieval adapters behind the LangGraph
                retrieve node.
              </li>
              <li>
                Persist dossiers and semantic memory in Supabase and Pinecone.
              </li>
              <li>
                Introduce scheduled mission dispatch and queue-backed
                long-running execution.
              </li>
              <li>
                Stand up the AMD inference plane and route model calls through
                it.
              </li>
            </ul>
          </div>
        </div>
      </section>

      <section className="grid gap-4 lg:grid-cols-2">
        {overview.missionCards.map((card) => (
          <article
            key={card.title}
            className="rounded-3xl border border-white/10 bg-panel/60 p-6"
          >
            <div className="flex items-center justify-between gap-4">
              <h2 className="text-xl font-medium text-white">{card.title}</h2>
              <span
                className={`text-sm font-medium capitalize ${statusTone[card.status]}`}
              >
                {card.status.replace("-", " ")}
              </span>
            </div>
            <p className="mt-3 text-sm uppercase tracking-[0.2em] text-slate-400">
              {card.mode}
            </p>
            <p className="mt-4 text-base leading-7 text-slate-300">
              {card.focus}
            </p>
            <div className="mt-6 flex items-end justify-between gap-4">
              <p className="max-w-md text-sm leading-6 text-slate-300">
                {card.summary}
              </p>
              <div className="rounded-2xl border border-signal/20 bg-signal/10 px-4 py-3 text-right">
                <p className="text-xs uppercase tracking-[0.18em] text-slate-400">
                  Evidence
                </p>
                <p className="mt-1 text-2xl font-semibold text-white">
                  {card.evidenceCount}
                </p>
              </div>
            </div>
          </article>
        ))}
      </section>
    </main>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-black/20 px-4 py-5">
      <p className="text-xs uppercase tracking-[0.18em] text-slate-400">
        {label}
      </p>
      <p className="mt-2 text-2xl font-semibold text-white">{value}</p>
    </div>
  );
}
