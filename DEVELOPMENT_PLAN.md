# Project Specter Development Plan

## 1. Purpose of This Plan

This document turns the existing Project Specter vision into a buildable execution roadmap. The root documents already define the direction:

- `ProjectSpecter.md` defines the preferred stack and the product shape.
- `ProjectSpecterPIO.md` defines the mission and hackathon-style milestone framing.
- `ProjectSpecterTechnical.md` defines the core AI techniques.
- `SYSTEM_ARCHITECTURE.md` defines the system flow and resilience model.
- `AMD_OPTIMIZATION.md` defines the hardware strategy around AMD MI300X.
- `AGENTS.md` defines the multi-agent hierarchy and coordination philosophy.

This plan answers the next question: how to build Specter in the right order, with the right boundaries, and with enough operational discipline that the system is demoable, trustworthy, extendable, and platform-ready.

The main goal is not just to ship a chatbot or a single-purpose monitoring app. The goal is to build a proactive intelligence platform that can be configured for different people, teams, and companies, each with their own topics, schedules, and delivery preferences. Specter should behave like a persistent intelligence operator: once a mission is defined, it keeps working until paused or stopped.

The platform has five hard requirements:

1. It must gather information from approved sources with high signal and low noise.
2. It must reason through a multi-agent workflow with explicit verification.
3. It must preserve mission history, source evidence, and user context.
4. It must deliver intelligence across dashboard and messaging channels.
5. It must run efficiently on AMD-first infrastructure without building around NVIDIA-only assumptions.

---

## 2. Product Outcome to Build Toward

At the end of the first major release, Specter should support the following user flow:

1. A user, team, or company creates one or more mission subscriptions such as battery regulations, competitor monitoring, JDM market movement, backend engineering intelligence, export compliance, or executive market briefings.
2. Each mission subscription defines the topic, source preferences, alert sensitivity, delivery channels, and the cadence at which Specter should continue monitoring.
3. A scheduled run or manual trigger starts a mission.
4. The Scout gathers relevant documents, URLs, release notes, and structured metadata.
5. The Vetter checks source quality, detects contradictions, requests additional retrieval when needed, and filters weak claims.
6. The Analyst converts verified findings into a structured dossier with impact analysis tailored to the mission owner.
7. The system stores the mission state, evidence graph, semantic memory, run history, and user-facing brief.
8. The dashboard streams mission progress in real time.
9. The notification layer pushes a summarized briefing to messaging channels with links back to the dossier.
10. The mission remains active and continues to run on its configured schedule until the user pauses, edits, or stops it.

That is the correct north star because it matches every major document in the repository: agentic collection, blackboard state, evidence-backed output, proactive delivery, and AMD-optimized inference.

### 2.1 Platform Direction

Specter should be built as a generalized intelligence platform, not as a hard-coded workflow for one industry.

The core abstraction is not "battery regulation watcher" or "GitHub release monitor." The core abstraction is a `mission subscription`:

- who wants the intelligence
- what topic or domain should be monitored
- which sources are trusted or blocked
- how often it should run
- how urgent signals should be routed
- how the output should be formatted

That abstraction lets the same system serve very different use cases:

- a company tracking battery regulation changes every morning
- a founder tracking competitor launches and pricing changes
- a developer tracking framework releases and security advisories
- an operations team tracking supply-chain or policy changes

### 2.2 Hackathon Scope Rule

For the hackathon, Specter should still be demonstrated with a narrow and finishable scope. The architecture should be platform-grade, but the demo should use a small number of mission templates and one or two strong verticals.

That means:

- build the system as a reusable platform
- demo it with a small number of high-value mission types
- keep the submission story focused on AI agents plus AMD infrastructure proof

---

## 3. Build Principles

These principles should govern implementation decisions throughout development.

### 3.1 Keep the Swarm Explicit

Do not hide agent behavior inside a single giant prompt. The Scout, Vetter, and Analyst should exist as explicit graph nodes with typed inputs and outputs. This keeps the reasoning inspectable and makes retries, fallbacks, and telemetry possible.

### 3.2 Store Evidence Before Summaries

A briefing should be derived from structured evidence, not treated as the primary artifact. Every run should persist:

- source URLs
- retrieval timestamps
- document hashes
- extracted claims
- contradiction flags
- final analyst conclusions

This is what enables trust, regulatory diffing, and later auditability.

### 3.3 Separate Fast Paths from Deep Paths

You already describe this implicitly in the architecture docs. The product needs two execution modes:

- `Quick Gather`: low-latency, lighter context, smaller model fallback allowed
- `Deep Mission`: long-running, richer retrieval, full verification loop, heavier model usage

If both modes are not separated early, the system will either feel slow for simple tasks or underpowered for real intelligence work.

### 3.4 Design for Source Quality, Not Source Volume

The Scout should prioritize official, technical, and primary sources. Retrieval logic must rank official regulatory sites, standards bodies, release notes, GitHub repositories, and vendor docs above blogs and SEO content.

### 3.5 Treat the Dashboard as an Operations Surface

The frontend is not decoration. It is the operator console for live mission visibility, dossier review, and manual escalation. Build it as an operational interface, not a static reporting page.

### 3.6 Preserve AMD as a First-Class Constraint

Do not introduce tooling that quietly assumes CUDA-first deployment unless there is a documented fallback. Specter should be able to demonstrate that its architecture actually benefits from MI300X throughput, memory, and concurrent inference capacity.

### 3.7 Build Platform-First, Demo Narrow

The internal architecture should support many mission types, many users, and recurring scheduled operation. The hackathon demo, however, should be intentionally narrow. This avoids overbuilding while still preserving the long-term product shape.

---

## 4. Recommended Delivery Strategy

The best path is a phased build with strict exit criteria. That prevents premature work on the UI and notification polish before the intelligence pipeline is trustworthy.

Recommended order:

1. Foundation and developer workflow
2. Inference and orchestration runtime
3. Retrieval and evidence pipeline
4. State, memory, and persistence
5. API surface and scheduling
6. Dashboard and real-time stream
7. Notification workflows
8. Advanced intelligence features
9. Production hardening and demo packaging

This sequencing matters because almost everything downstream depends on stable mission state and evidence persistence.

---

## 5. Phase-by-Phase Development Plan

## Phase 0: Project Foundation and Decision Lock-In

### Objective

Create a stable implementation baseline so the team is not redefining architecture while coding.

### Work to Complete

1. Confirm the canonical stack:
   - backend: FastAPI, LangGraph, Python 3.12+
   - inference: vLLM on ROCm
   - vector memory: Pinecone or a local-first temporary substitute for development
   - relational data: Supabase Postgres
   - queue and scheduler: Redis or Upstash Redis
   - frontend: Next.js 15, Tailwind, shadcn/ui
   - notifications: Novu as the central dispatch layer
2. Define the canonical product abstraction.
   - organization or account
   - user or operator
   - mission subscription
   - mission run
   - dossier
   - delivery channel
3. Choose the first supported mission domains for MVP.
   - Recommendation: start with two domains only
   - Domain A: regulatory intelligence for ExportLens
   - Domain B: technical ecosystem monitoring for developer tools and GitHub releases
4. Define what is explicitly out of scope for hackathon v1.
   - Example: no full self-serve enterprise admin, no billing, no deep role hierarchy, no generalized marketplace for connectors
   - Important nuance: even if full multi-tenant productization is out of scope, the data model should still preserve clean separation between accounts, users, subscriptions, and runs.
5. Decide the source allowlist policy.
   - This should include official domains, approved technical sources, and mission-specific domains.
6. Define success metrics.
   - time to first mission result
   - contradiction detection rate
   - notification delivery success rate
   - latency of dashboard live stream
   - evidence coverage rate per briefing
   - schedule execution reliability
   - number of active subscriptions handled cleanly by the system

### Deliverables

- architecture decision record set
- core platform data model
- MVP scope definition
- mission taxonomy
- source trust policy
- measurable success criteria

### Exit Criteria

You should be able to answer, in one page, what Specter v1 does, who it serves, what sources it trusts, and what success looks like.

---

## Phase 1: Repository, Tooling, and Local Development Environment

### Objective

Set up the codebase so work can proceed in parallel without chaos.

### Recommended Repository Layout

```text
/apps
  /api              FastAPI application
  /web              Next.js dashboard
/packages
  /agent-core       shared state models, prompts, graph nodes, policies
  /schemas          typed contracts for missions, findings, dossiers, notifications
  /clients          Tavily, Exa, Pinecone, Supabase, Novu, GitHub adapters
  /ui               shared frontend components if needed
/infra
  /docker           local containers and compose files
  /scripts          setup, migration, seed, benchmark, and test scripts
  /deploy           deployment manifests
/docs
  architecture, ADRs, prompt contracts, API contracts
```

### Work to Complete

1. Initialize the backend app and frontend app with consistent environment management.
2. Add linting, formatting, type checking, and test runners.
3. Add a shared schema package for all inter-service contracts.
4. Add environment templates for all external systems.
5. Create local development scripts for:
   - booting API
   - booting frontend
   - booting Redis
   - running tests
   - seeding local mission data
6. Add logging conventions.
   - mission_id
   - thread_id
   - user_id
   - domain
   - source_count
   - model_name

### Deliverables

- working monorepo or structured multi-app repo
- consistent dev bootstrap process
- CI baseline for lint, test, and type check
- schema contracts checked into source control

### Exit Criteria

A new developer should be able to clone the repo, populate env vars, run the API and web app, and execute tests without manual detective work.

The repository should also make it obvious that Specter is a platform product. Mission subscriptions, schedules, dossiers, and delivery channels should be first-class concepts in shared contracts and backend models.

---

## Phase 2: Inference Plane and AMD Runtime

### Objective

Stand up the model-serving layer with AMD-aware operational behavior.

### Work to Complete

1. Provision the ROCm environment for local or cloud execution.
2. Deploy vLLM with the chosen Qwen model variants.
3. Establish model routing rules:
   - heavy reasoning model for Deep Missions
   - smaller or quantized fallback for Quick Gather
4. Benchmark throughput and token latency under concurrent agent load.
5. Define prompt size and context budgeting rules.
6. Implement health checks for the inference server.
7. Document the failover behavior if the large model is unavailable.

### Engineering Notes

Because Specter is explicitly AMD-centered, this phase is not a side concern. It is one of the product differentiators. That means performance measurements must be captured early. If you postpone this until the end, you lose the chance to shape graph behavior, prompt size, and concurrency policy around real MI300X characteristics.

### Deliverables

- running vLLM deployment on ROCm
- model routing configuration
- benchmark report for concurrency and latency
- fallback policy for degraded mode

### Exit Criteria

The backend can reliably call the inference server, route between model tiers, and sustain concurrent graph execution without undefined behavior.

---

## Phase 3: Swarm Orchestration and Mission State Graph

### Objective

Implement the actual operating brain of Specter.

### Core State Shape

The LangGraph state should include, at minimum:

- account_id
- subscription_id
- mission_id
- thread_id
- user_id
- mission_type
- surveillance_zone
- source_candidates
- accepted_sources
- rejected_sources
- extracted_claims
- contradiction_log
- evidence_links
- analyst_summary
- user_impact_assessment
- final_brief
- status
- timestamps

### Graph Nodes to Implement

1. `initialize_mission`
   - validates input
   - loads user persona and mission profile
   - prepares retrieval plan
2. `scout_retrieve`
   - queries search providers and domain connectors
   - normalizes results into a unified source object
3. `scout_extract`
   - pulls structured evidence from documents, pages, releases, or feeds
4. `vetter_verify`
   - checks claim support, source confidence, and contradictions
5. `vetter_retry_or_escalate`
   - decides whether more retrieval is required
6. `analyst_assess_impact`
   - maps evidence to the user’s mission profile
7. `compose_brief`
   - creates the final operator-facing and mobile-facing summary
8. `persist_outputs`
   - stores state, evidence, embeddings, and notification payloads
9. `dispatch_notifications`
   - hands off to Novu or skips depending on trigger type

### Decision Rules

The graph should not be purely prompt-driven. Add programmatic guards such as:

- minimum source count before analysis
- minimum confidence threshold before notification
- contradiction threshold that forces a retry
- unsupported domain path that returns a structured failure

### Deliverables

- initial LangGraph implementation
- typed state model
- explicit node contracts
- deterministic retry rules

### Exit Criteria

A mission can execute end-to-end with visible intermediate state and without hiding logic inside a single opaque function.

---

## Phase 4: Retrieval, Connectors, and Evidence Pipeline

### Objective

Build a retrieval layer that is robust enough for intelligence work rather than generic search demos.

### Source Connectors for MVP

1. Web search connector
   - Tavily first
   - Exa as retry or comparative provider
2. Document fetch connector
   - HTML pages
   - PDF fetch and text extraction
3. GitHub monitoring connector
   - releases
   - changelogs
   - tagged versions
4. Regulatory source connector
   - official legal or standards portals relevant to ExportLens

### Evidence Pipeline Stages

1. Fetch source metadata
2. Validate source against allowlist and trust heuristics
3. Download or ingest content
4. Extract candidate claims
5. Attach citations and document spans when possible
6. Compute semantic representation for memory storage
7. Compare against prior mission outputs for change detection

### Important Implementation Detail

Do not combine retrieval, extraction, verification, and summarization into one step. Keep them separable. That is what allows you to debug whether a failure came from bad search results, weak extraction, or poor reasoning.

### Deliverables

- normalized source model
- retrieval provider adapters
- document ingestion pipeline
- citation object format
- change-detection foundation

### Exit Criteria

The system can ingest real sources, preserve evidence, and show exactly where a claim came from.

---

## Phase 5: Persistence, Memory, and Intelligence Vault

### Objective

Store data in a way that supports both operational usage and long-term intelligence value.

### Data Domains to Persist

1. User and mission configuration
2. Account, workspace, or company configuration
3. Mission subscriptions and their schedules
4. Mission runs and their statuses
5. Raw sources and normalized metadata
6. Extracted claims and contradiction records
7. Final dossiers and mobile summaries
8. Embeddings and semantic memory references
9. Notification delivery history

### Recommended Storage Split

Use Postgres for:

- account and subscription definitions
- mission definitions
- user profiles
- run state metadata
- source metadata
- notification records
- audit trails

Use Pinecone or equivalent vector storage for:

- embedded evidence chunks or full-document semantic entries
- prior dossiers for semantic diff
- domain-specific memory retrieval

### Database Design Tasks

1. Define schema for accounts, users, mission subscriptions, schedules, runs, sources, claims, dossiers, and notification events.
2. Add strong foreign key relationships for traceability.
3. Add run lifecycle statuses such as `queued`, `running`, `verifying`, `completed`, `failed`, `partially_verified`.
4. Store hashes for source deduplication.
5. Support dossier versioning so comparisons across time are possible.
6. Model active, paused, and stopped subscription states so recurring missions can be controlled cleanly.

### Deliverables

- relational schema
- migrations
- vector index strategy
- persistence services and repositories

### Exit Criteria

You can answer three questions for any briefing: what triggered it, what evidence produced it, and how it differs from the previous one.

---

## Phase 6: API Surface, Scheduling, and Background Jobs

### Objective

Expose Specter as a controllable system, not just an internal experiment.

### API Areas

1. Mission management
   - create mission subscription
   - update surveillance zones
   - enable or disable schedule
   - pause or stop recurring monitoring
2. Mission execution
   - trigger quick gather
   - trigger deep mission
   - fetch run status
3. Dossier retrieval
   - get latest brief
   - get historical briefs
   - compare two runs
4. Live mission streaming
   - SSE endpoint for mission updates
5. Notification preferences
   - channel configuration
   - digest frequency
   - escalation preferences

### Background Job Work

1. Scheduler for daily brief generation
2. Queue workers for long-running missions
3. Retry policies for source fetch failures and model errors
4. Dead-letter handling for failed missions
5. Subscription runner that scans active missions and dispatches due runs at the configured time

### Deliverables

- FastAPI route structure
- background execution path
- scheduled morning briefing workflow
- observability around queued and failed jobs

### Exit Criteria

The system can run both on-demand and scheduled missions without blocking the main API process.

---

## Phase 7: Command Center Dashboard

### Objective

Build the operator-facing interface that makes Specter intelligible and usable.

### Primary Screens

1. Home dashboard
   - active missions
   - latest PDB-style summary
   - channel delivery status
2. Live mission view
   - current node in graph
   - source ingestion count
   - contradiction indicators
   - streamed reasoning events
3. Dossier view
   - executive summary
   - impact assessment
   - evidence list
   - change highlights from previous run
4. Mission configuration view
   - surveillance zones
   - allowed sources
   - schedule settings
   - delivery settings
   - audience or company context

### UX Priorities

1. Fast first load for the dashboard shell.
2. Real-time visibility into mission execution.
3. Clear differentiation between verified findings and speculative leads.
4. Deep linking from notifications directly into dossiers.
5. Mission-centric information architecture rather than generic chat-centric design.

### Technical Work

1. Build SSE client handling with reconnection logic.
2. Design card and bento layouts around operational status, not just visual symmetry.
3. Add evidence interactions such as source hover, confidence labels, and change markers.
4. Add command bar flows for quick missions.

### Deliverables

- Next.js dashboard shell
- live mission stream UI
- dossier reading experience
- mission setup forms

### Exit Criteria

An operator can understand what the swarm is doing, why it reached a conclusion, and where to go next.

---

## Phase 8: Notification Layer and Multi-Channel Briefing

### Objective

Turn completed intelligence into reliable outbound delivery.

### Channel Strategy

Use Novu as the orchestration layer so channel-specific formatting and retries are not embedded inside the FastAPI application.

### Notification Types

1. Morning brief
2. High-priority alert
3. Mission completed update
4. Follow-up required due to contradiction or missing evidence
5. Recurring subscription digest

### Channel-Specific Requirements

1. WhatsApp
   - concise formatting
   - safe markdown subset
   - direct dossier link
2. Telegram
   - faster alert cadence
   - richer content if needed
3. Discord
   - technical feed formatting
   - useful for dev and release monitoring
4. Webhooks
   - machine-consumable payloads for external systems

### Deliverables

- Novu workflows
- notification templates by channel
- delivery audit logging
- deep-link routing back to the dashboard

### Exit Criteria

Mission outputs arrive in the right format, on the right channel, with traceable delivery status.

---

## Phase 9: Advanced Intelligence Features

### Objective

Implement the features that differentiate Specter from a general agent demo.

### Feature 1: Regulatory Diff

This is a major differentiator for ExportLens-oriented use cases.

Build the ability to:

1. store prior versions of regulatory texts
2. compare new documents against prior versions
3. extract line-level or section-level deltas
4. classify the business impact of those deltas
5. surface the delta in both dashboard and digest format

### Feature 2: Evidence Fusion

Every high-confidence claim should be backed by one or more citations. The UI should make it obvious when a conclusion is single-source versus multi-source corroborated.

### Feature 3: Shadow Tech Monitor

Monitor selected GitHub repositories, changelogs, package releases, and documentation updates. This allows Specter to act as an engineering intelligence assistant, not only a regulatory monitor.

### Feature 4: Mission Brief Wizard

Create a structured onboarding flow where users define:

- mission objective
- monitored entities
- trusted sources
- alert sensitivity
- output format
- cadence and scheduled delivery time
- who should receive the intelligence

### Deliverables

- diff engine
- corroboration scoring
- GitHub and technical monitoring workflows
- mission onboarding wizard

### Exit Criteria

Specter now demonstrates domain leverage and traceable differentiation beyond a generic multi-agent pipeline.

---

## Phase 10: Hardening, Security, and Production Readiness

### Objective

Make the system reliable enough for real operator use and public demonstration.

### Hardening Areas

1. Secrets management
2. request authentication
3. per-user mission isolation
4. rate limiting for external connectors
5. retry backoff and circuit breakers
6. audit logs for mission execution and outbound notifications
7. error taxonomy for source, model, queue, and persistence failures
8. cost observability across model usage and search APIs

### Testing Strategy

1. Unit tests for graph nodes and policy guards
2. Integration tests for connectors and persistence
3. End-to-end tests for mission execution and dashboard rendering
4. Benchmark tests for concurrency and inference throughput
5. Golden-output tests for briefing templates

### Demo Readiness Tasks

1. seed realistic mission data
2. create a controlled demo scenario with one scheduled mission and one manual mission
3. record observable evidence of model fallback, retries, and notification delivery
4. prepare a short benchmark summary that ties AMD hardware benefits to visible product behavior

### Deliverables

- production checklist
- security baseline
- test suite with coverage targets
- demo scenario package

### Exit Criteria

The product can be demonstrated or piloted without relying on perfect conditions.

---

## 6. Cross-Cutting Workstreams

These should run alongside the main phases rather than being postponed.

### 6.1 Prompt and Policy Management

Keep prompt templates versioned. Separate system-level policies, agent instructions, citation format rules, and output style templates.

### 6.2 Observability

Track:

- mission duration
- per-node latency
- source rejection reasons
- contradiction frequency
- model usage by mission type
- notification success and failure

### 6.3 Evaluation Framework

Create a small benchmark set for each domain. Evaluate quality on:

- evidence completeness
- contradiction handling
- business relevance
- summary clarity
- hallucination rate

### 6.4 Cost Management

Track search API usage, inference load, and notification volume. Specter should be aggressive in intelligence quality, but not careless with operational cost.

### 6.5 Compliance and Source Governance

Because the project deals with regulations and sourced intelligence, keep explicit records of where information came from and how fresh it is.

---

## 7. Suggested MVP Scope

If you want to ship quickly without losing the project identity, the MVP should include only the following:

1. One generalized mission subscription model
   - every mission is user-defined and recurring by design
   - the demo ships with two strong templates rather than two hard-coded product modes
2. Two demo mission templates
   - regulatory monitoring
   - technical release monitoring
3. Three agents
   - Scout
   - Vetter
   - Analyst
4. One real-time dashboard
5. One scheduled daily briefing flow
6. One high-value outbound channel first
   - Recommendation: Telegram first for speed of iteration, then WhatsApp once formatting and workflow are stable
7. Evidence-backed dossier view
8. Source persistence and semantic memory
9. Ability to keep a mission active until paused or stopped

What to postpone:

1. full enterprise admin productization
2. complex role systems
3. too many mission domains at launch
4. fully generalized plugin marketplace for connectors

This scope is disciplined enough to finish, but still ambitious enough to feel like a real intelligence platform rather than a single-purpose bot.

---

## 8. Recommended Milestones

## Milestone 1: Foundation Complete

You have the repo structure, local environment, baseline CI, and decision documents finalized.

## Milestone 2: Mission Engine Alive

The graph runs end-to-end in development, even if output quality is still rough.

## Milestone 3: Evidence and Memory Working

Sources, claims, and dossiers are persisted with retrievable history.

Mission subscriptions can remain active across runs and preserve their intelligence history over time.

## Milestone 4: Dashboard Operational

The UI shows live mission progress and dossier detail.

## Milestone 5: Notifications Operational

The morning brief and manual mission alerts are delivered through the first production channel.

## Milestone 6: Differentiation Layer

Regulatory diff or Shadow Tech Monitor is demo-ready with evidence-backed outputs.

## Milestone 7: Production Hardening

The system has reliable retries, error handling, observability, and a demo story tied to AMD performance.

---

## 9. Suggested First 30 Days

If you are starting now, this is the most practical first-month sequence.

### Week 1

1. lock scope and MVP mission types
2. set up repo layout and local tooling
3. define shared schemas and mission subscription state
4. provision local and remote env variables

### Week 2

1. stand up vLLM on ROCm
2. integrate FastAPI with model routing
3. implement graph skeleton with stub nodes
4. benchmark basic inference throughput

### Week 3

1. add Tavily and Exa connectors
2. build source normalization and ingestion
3. implement Vetter verification rules
4. store runs, sources, and claims in Postgres

### Week 4

1. add Pinecone memory integration
2. build dossier composition
3. expose mission APIs and SSE stream
4. build first dashboard views

If you complete only those four weeks correctly, you will already have the actual backbone of Specter.

---

## 10. Major Risks and Mitigations

### Risk 1: Overbuilding the UI Before the Swarm Is Trustworthy

Mitigation: do not invest heavily in dashboard polish until evidence persistence and verification loops work.

### Risk 2: Treating Search Results as Truth

Mitigation: require source classification, contradiction checks, and citation persistence.

### Risk 3: AMD Performance Assumptions Not Validated Early

Mitigation: benchmark the inference plane before prompt and graph behavior solidify.

### Risk 4: Notification Complexity Consumes Too Much Time

Mitigation: centralize through Novu and launch with one primary channel first.

### Risk 5: Scope Explosion Across Too Many Domains

Mitigation: limit MVP to two mission categories and add connectors only after the evidence pipeline is stable.

### Risk 6: Opaque Agent Behavior

Mitigation: keep state typed, nodes explicit, and retries rule-based instead of fully prompt-based.

### Risk 7: Building a Single-Use Demo Instead of a Platform

Mitigation: keep the core abstraction centered on subscriptions, schedules, dossiers, and delivery channels even while the hackathon demo stays narrow.

---

## 11. Definition of Done for Specter v1

Specter v1 should be considered complete only when all of the following are true:

1. a user can define a mission profile
2. a mission subscription can remain active until paused or stopped
3. a mission can run on schedule or on demand
4. the Scout, Vetter, and Analyst complete a typed graph workflow
5. every major conclusion in the final brief is evidence-backed
6. the dossier is stored and historically retrievable
7. the dashboard streams progress and renders final outputs
8. at least one messaging channel delivers reliable briefings
9. model fallback and retry behavior work under failure conditions
10. basic observability exists across retrieval, inference, persistence, and delivery

If one of those is missing, the product is still in prototype territory.

---

## 12. Recommended Immediate Next Moves

The highest-leverage next actions are:

1. finalize the generalized mission subscription model and shared contracts
2. define the LangGraph state model and node interfaces around recurring missions
3. stand up the AMD inference environment and benchmark it
4. choose the first two demo mission templates and source allowlists
5. implement a thin end-to-end path before adding advanced features

That path should be narrow but real: one recurring mission subscription, real retrieval, real verification, real persistence, one dashboard view, and one outbound notification. Once that is working, the rest of Specter becomes expansion instead of speculation.
