from __future__ import annotations

from typing import TypedDict
from uuid import UUID, uuid4

from langgraph.graph import END, START, StateGraph

from app.domain.models import MissionEvent, MissionMode, MissionSubscription, MissionType, RunStatus, SourceRecord, SwarmState
from app.persistence.repositories import MissionRunRepository
from app.services.redis_event_store import RedisMissionEventStore


class MissionWorkflowState(TypedDict):
    account_id: str | None
    subscription_id: str
    run_id: str
    thread_id: str
    subscription_name: str
    owner_label: str | None
    mission_type: str
    mode: str
    surveillance_zone: str
    trusted_sources: list[str]
    delivery_channels: list[str]
    alert_sensitivity: str
    subscription_status: str
    source_candidates: list[dict[str, str]]
    accepted_sources: list[dict[str, str]]
    rejected_sources: list[dict[str, str]]
    extracted_claims: list[str]
    contradiction_log: list[str]
    evidence_links: list[str]
    analyst_summary: str | None
    user_impact_assessment: str | None
    final_brief: str | None
    status: str


def build_initial_graph_state(
    subscription: MissionSubscription, mode: MissionMode, run_id: UUID | None = None
) -> MissionWorkflowState:
    return {
        "account_id": str(subscription.account_id) if subscription.account_id else None,
        "subscription_id": str(subscription.id),
        "run_id": str(run_id or uuid4()),
        "thread_id": str(uuid4()),
        "subscription_name": subscription.name,
        "owner_label": subscription.owner_label,
        "mission_type": subscription.mission_type.value,
        "mode": mode.value,
        "surveillance_zone": subscription.surveillance_zone,
        "trusted_sources": subscription.trusted_sources,
        "delivery_channels": [channel.value for channel in subscription.delivery_channels],
        "alert_sensitivity": subscription.alert_sensitivity.value,
        "subscription_status": subscription.status.value,
        "source_candidates": [],
        "accepted_sources": [],
        "rejected_sources": [],
        "extracted_claims": [],
        "contradiction_log": [],
        "evidence_links": [],
        "analyst_summary": None,
        "user_impact_assessment": None,
        "final_brief": None,
        "status": RunStatus.QUEUED.value,
    }


def graph_state_to_swarm_state(state: dict[str, object]) -> SwarmState:
    return SwarmState(
        account_id=UUID(str(state["account_id"])) if state.get("account_id") else None,
        subscription_id=UUID(str(state["subscription_id"])),
        thread_id=UUID(str(state["thread_id"])),
        mission_type=MissionType(str(state["mission_type"])),
        surveillance_zone=str(state["surveillance_zone"]),
        owner_label=str(state["owner_label"]) if state.get("owner_label") else None,
        delivery_channels=[str(item) for item in state["delivery_channels"]],
        alert_sensitivity=str(state["alert_sensitivity"]),
        subscription_status=str(state["subscription_status"]),
        source_candidates=[SourceRecord.model_validate(item) for item in state["source_candidates"]],
        accepted_sources=[SourceRecord.model_validate(item) for item in state["accepted_sources"]],
        rejected_sources=[SourceRecord.model_validate(item) for item in state["rejected_sources"]],
        extracted_claims=[str(item) for item in state["extracted_claims"]],
        contradiction_log=[str(item) for item in state["contradiction_log"]],
        evidence_links=[str(item) for item in state["evidence_links"]],
        analyst_summary=str(state["analyst_summary"]) if state["analyst_summary"] else None,
        user_impact_assessment=(
            str(state["user_impact_assessment"]) if state["user_impact_assessment"] else None
        ),
        final_brief=str(state["final_brief"]) if state["final_brief"] else None,
        status=RunStatus(str(state["status"])),
    )


class MissionWorkflow:
    def __init__(
        self,
        run_repository: MissionRunRepository,
        event_store: RedisMissionEventStore,
    ) -> None:
        self._run_repository = run_repository
        self._event_store = event_store

        graph = StateGraph(MissionWorkflowState)
        graph.add_node("initialize", self.initialize_mission)
        graph.add_node("retrieve", self.retrieve_evidence)
        graph.add_node("verify", self.verify_evidence)
        graph.add_node("analyze", self.analyze_findings)
        graph.add_node("persist", self.persist_outputs)

        graph.add_edge(START, "initialize")
        graph.add_edge("initialize", "retrieve")
        graph.add_edge("retrieve", "verify")
        graph.add_edge("verify", "analyze")
        graph.add_edge("analyze", "persist")
        graph.add_edge("persist", END)
        self._compiled = graph.compile()

    async def execute(self, state: MissionWorkflowState) -> MissionWorkflowState:
        return await self._compiled.ainvoke(state)

    async def initialize_mission(self, state: MissionWorkflowState) -> dict[str, object]:
        update = {
            "status": RunStatus.RUNNING.value,
            "analyst_summary": f"Subscription '{state['subscription_name']}' initialized for execution.",
        }
        await self._checkpoint(state, update, "initialize", "Mission context loaded and execution started.")
        return update

    async def retrieve_evidence(self, state: MissionWorkflowState) -> dict[str, object]:
        trusted_source_records = [
            {"title": source, "url": source, "trust_level": "official"}
            for source in state["trusted_sources"]
        ]
        default_source = self._default_source(state)
        source_candidates = trusted_source_records + [default_source]
        update = {
            "source_candidates": source_candidates,
            "evidence_links": [item["url"] for item in source_candidates],
            "extracted_claims": [
                f"Retrieved {len(source_candidates)} source candidates for {state['subscription_name']}.",
                f"Focus area: {state['surveillance_zone']}",
            ],
            "status": RunStatus.RUNNING.value,
        }
        await self._checkpoint(state, update, "retrieve", "Source retrieval completed for the mission.")
        return update

    async def verify_evidence(self, state: MissionWorkflowState) -> dict[str, object]:
        accepted_sources = [
            source for source in state["source_candidates"] if source["trust_level"] != "secondary"
        ]
        rejected_sources = [
            source for source in state["source_candidates"] if source["trust_level"] == "secondary"
        ]
        update = {
            "accepted_sources": accepted_sources,
            "rejected_sources": rejected_sources,
            "contradiction_log": [] if accepted_sources else ["No acceptable sources were retrieved."],
            "status": RunStatus.VERIFYING.value,
        }
        await self._checkpoint(
            state,
            update,
            "verify",
            f"Verification completed with {len(accepted_sources)} accepted sources.",
        )
        return update

    async def analyze_findings(self, state: MissionWorkflowState) -> dict[str, object]:
        accepted_source_count = len(state["accepted_sources"])
        update = {
            "analyst_summary": (
                f"{accepted_source_count} accepted sources were mapped to the mission objective "
                f"for '{state['subscription_name']}'."
            ),
            "user_impact_assessment": (
                f"The first LangGraph path is now evaluating '{state['surveillance_zone']}' with explicit "
                "retrieval and verification stages."
            ),
            "final_brief": (
                f"Specter analyzed {accepted_source_count} verified sources for {state['subscription_name']}. "
                "The next increment is domain-specific retrieval and richer evidence extraction."
            ),
            "status": RunStatus.VERIFYING.value,
        }
        await self._checkpoint(state, update, "analyze", "Analysis complete and briefing drafted.")
        return update

    async def persist_outputs(self, state: MissionWorkflowState) -> dict[str, object]:
        update = {"status": RunStatus.COMPLETED.value}
        await self._checkpoint(state, update, "persist", "Mission state persisted to Postgres and Redis.")
        return update

    async def _checkpoint(
        self,
        state: MissionWorkflowState,
        update: dict[str, object],
        node_name: str,
        message: str,
    ) -> None:
        merged_state: MissionWorkflowState = {**state, **update}
        run_id = UUID(merged_state["run_id"])
        swarm_state = graph_state_to_swarm_state(merged_state)
        await self._run_repository.update_run_state(run_id, swarm_state, RunStatus(merged_state["status"]))
        await self._event_store.append_event(
            MissionEvent(
                run_id=run_id,
                node=node_name,
                type="node.completed",
                status=RunStatus(merged_state["status"]),
                message=message,
            )
        )

    @staticmethod
    def _default_source(state: MissionWorkflowState) -> dict[str, str]:
        if state["mission_type"] == MissionType.REGULATORY.value:
            return {
                "title": "EUR-Lex regulatory baseline",
                "url": "https://eur-lex.europa.eu/",
                "trust_level": "official",
            }
        return {
            "title": "GitHub releases baseline",
            "url": "https://github.com/releases",
            "trust_level": "technical",
        }