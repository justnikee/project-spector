from __future__ import annotations

import asyncio
import contextlib

from app.services.mission_service import MissionService


class SubscriptionScheduler:
    def __init__(self, mission_service: MissionService, poll_interval_seconds: int = 30) -> None:
        self._mission_service = mission_service
        self._poll_interval_seconds = poll_interval_seconds
        self._task: asyncio.Task[None] | None = None
        self._stopped = asyncio.Event()

    def start(self) -> None:
        if self._task is not None and not self._task.done():
            return
        self._stopped.clear()
        self._task = asyncio.create_task(self._run_loop())

    async def stop(self) -> None:
        self._stopped.set()
        if self._task is not None:
            self._task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self._task
            self._task = None

    async def run_once(self) -> int:
        return await self._mission_service.run_due_subscriptions()

    async def _run_loop(self) -> None:
        while not self._stopped.is_set():
            await self.run_once()
            try:
                await asyncio.wait_for(self._stopped.wait(), timeout=self._poll_interval_seconds)
            except TimeoutError:
                continue