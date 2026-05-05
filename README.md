# Project Specter

Project Specter is a proactive intelligence platform built around a typed multi-agent backend, an operations-focused dashboard, and AMD-first inference infrastructure.

## Repository Layout

```text
apps/
  api/     FastAPI service and mission runtime foundation
  web/     Next.js command center shell
packages/
  schemas/ Shared TypeScript contracts for the frontend and external clients
```

## Initial Scope Implemented

- FastAPI application scaffold with health and mission endpoints
- starter domain models for mission profiles, runs, and swarm state
- in-memory mission service for safe local development
- Next.js dashboard shell using shared schema contracts
- root workspace configuration for frontend development

## Next Build Steps

1. Replace the in-memory mission service with Postgres and Redis-backed persistence.
2. Add LangGraph nodes and mission execution orchestration.
3. Stand up the ROCm and vLLM inference plane.
4. Connect the dashboard to live API and SSE streams.
