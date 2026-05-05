from uuid import uuid4

from app.domain.models import MissionMode, MissionSubscription, MissionType, RunStatus, SubscriptionStatus
from app.graph.workflow import build_initial_graph_state, graph_state_to_swarm_state


def test_initial_graph_state_maps_to_swarm_state() -> None:
    mission = MissionSubscription(
        id=uuid4(),
        name="ExportLens Watch",
        mission_type=MissionType.REGULATORY,
        surveillance_zone="EU battery regulations",
        trusted_sources=["https://eur-lex.europa.eu/"],
        status=SubscriptionStatus.ACTIVE,
    )

    graph_state = build_initial_graph_state(mission, MissionMode.DEEP_MISSION)
    swarm_state = graph_state_to_swarm_state(graph_state)

    assert swarm_state.subscription_id == mission.id
    assert swarm_state.mission_type == MissionType.REGULATORY
    assert swarm_state.status == RunStatus.QUEUED