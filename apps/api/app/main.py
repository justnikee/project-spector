from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from redis.asyncio import Redis

from app.api.routes.dashboard import router as dashboard_router
from app.api.routes.health import router as health_router
from app.api.routes.missions import router as missions_router
from app.config import get_settings
from app.graph.workflow import MissionWorkflow
from app.persistence.database import create_engine, create_session_factory, init_database
from app.persistence.repositories import MissionRunRepository, MissionSubscriptionRepository
from app.services.mission_service import MissionService
from app.services.redis_event_store import RedisMissionEventStore
from app.services.subscription_scheduler import SubscriptionScheduler

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = create_engine(settings.database_url)
    session_factory = create_session_factory(engine)
    redis = Redis.from_url(settings.redis_url, decode_responses=True)

    if settings.auto_create_tables:
        await init_database(engine)

    mission_repository = MissionSubscriptionRepository(session_factory)
    run_repository = MissionRunRepository(session_factory)
    event_store = RedisMissionEventStore(redis, history_limit=settings.redis_event_history_limit)
    workflow = MissionWorkflow(run_repository, event_store)
    app.state.mission_service = MissionService(
        mission_repository=mission_repository,
        run_repository=run_repository,
        event_store=event_store,
        workflow=workflow,
    )
    scheduler = SubscriptionScheduler(
        app.state.mission_service,
        poll_interval_seconds=settings.scheduler_poll_interval_seconds,
    )
    app.state.subscription_scheduler = scheduler

    if settings.scheduler_enabled:
        scheduler.start()

    yield

    await scheduler.stop()
    await redis.aclose()
    await engine.dispose()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Typed API foundation for Project Specter mission orchestration.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dashboard_router, prefix=settings.api_prefix)
app.include_router(health_router, prefix=settings.api_prefix)
app.include_router(missions_router, prefix=settings.api_prefix)


@app.get("/")
def root() -> dict[str, str]:
    return {
        "service": settings.app_name,
        "docs": "/docs",
        "api_prefix": settings.api_prefix,
    }
