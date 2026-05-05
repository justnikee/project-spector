from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator
from uuid import UUID

from redis.asyncio import Redis

from app.domain.models import MissionEvent


class RedisMissionEventStore:
    def __init__(self, redis: Redis, history_limit: int = 100) -> None:
        self._redis = redis
        self._history_limit = history_limit

    async def append_event(self, event: MissionEvent) -> None:
        payload = event.model_dump(mode="json")
        serialized = json.dumps(payload)
        history_key = self._history_key(event.run_id)
        await self._redis.rpush(history_key, serialized)
        await self._redis.ltrim(history_key, -self._history_limit, -1)
        await self._redis.publish(self._channel_name(event.run_id), serialized)

    async def get_recent_events(self, run_id: UUID, limit: int = 20) -> list[MissionEvent]:
        history_key = self._history_key(run_id)
        payloads = await self._redis.lrange(history_key, -limit, -1)
        return [MissionEvent.model_validate(json.loads(item)) for item in payloads]

    async def subscribe(self, run_id: UUID) -> AsyncIterator[MissionEvent]:
        pubsub = self._redis.pubsub()
        channel_name = self._channel_name(run_id)
        await pubsub.subscribe(channel_name)
        try:
            while True:
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if message is None:
                    await asyncio.sleep(0.1)
                    continue
                yield MissionEvent.model_validate(json.loads(message["data"]))
        finally:
            await pubsub.unsubscribe(channel_name)
            await pubsub.aclose()

    @staticmethod
    def _history_key(run_id: UUID) -> str:
        return f"specter:run:{run_id}:events"

    @staticmethod
    def _channel_name(run_id: UUID) -> str:
        return f"specter:run:{run_id}:channel"