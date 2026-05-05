"use client";

import { useEffect, useState } from "react";

import type { MissionEvent } from "@specter/schemas";

type LiveMissionFeedProps = {
  initialEvents: MissionEvent[];
  latestRunId: string | null | undefined;
};

export function LiveMissionFeed({
  initialEvents,
  latestRunId,
}: LiveMissionFeedProps) {
  const [events, setEvents] = useState<MissionEvent[]>(initialEvents);

  useEffect(() => {
    setEvents(initialEvents);
  }, [initialEvents]);

  useEffect(() => {
    const apiUrl = process.env.NEXT_PUBLIC_SPECTER_API_URL;
    if (!apiUrl || !latestRunId) {
      return;
    }

    const eventSource = new EventSource(
      `${apiUrl}/missions/runs/${latestRunId}/events`,
    );

    eventSource.onmessage = (event) => {
      const payload = JSON.parse(event.data) as MissionEvent;
      setEvents((current) => {
        if (current.some((item) => item.id === payload.id)) {
          return current;
        }

        return [...current, payload].slice(-12);
      });
    };

    return () => {
      eventSource.close();
    };
  }, [latestRunId]);

  return (
    <div className="rounded-3xl border border-white/10 bg-black/20 p-6 backdrop-blur">
      <div className="flex items-center justify-between gap-3">
        <div>
          <p className="text-sm uppercase tracking-[0.24em] text-slate-400">
            Live Mission Feed
          </p>
          <p className="mt-2 text-sm leading-6 text-slate-300">
            Redis-backed mission events stream here as the LangGraph workflow
            advances.
          </p>
        </div>
        <div className="rounded-full border border-signal/25 bg-signal/10 px-3 py-1 text-xs uppercase tracking-[0.18em] text-signal">
          SSE
        </div>
      </div>

      <div className="mt-6 space-y-3">
        {events.length > 0 ? (
          events.map((eventItem) => (
            <div
              key={eventItem.id}
              className="rounded-2xl border border-white/10 bg-panel/60 px-4 py-3"
            >
              <div className="flex items-center justify-between gap-3">
                <p className="text-sm font-medium text-white">
                  {eventItem.node}
                </p>
                <p className="text-xs uppercase tracking-[0.16em] text-slate-400">
                  {eventItem.status.replace("-", " ")}
                </p>
              </div>
              <p className="mt-2 text-sm leading-6 text-slate-300">
                {eventItem.message}
              </p>
            </div>
          ))
        ) : (
          <div className="rounded-2xl border border-dashed border-white/10 px-4 py-5 text-sm text-slate-400">
            No live mission events yet. Create a mission and start a run to
            populate this feed.
          </div>
        )}
      </div>
    </div>
  );
}
