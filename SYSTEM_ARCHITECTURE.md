# 📐 SYSTEM_ARCHITECTURE.md: Zero-Bottleneck Data Flow

## 1. High-Level Flow
1. **Trigger:** Cron Job (07:00 AM) or ⌘K Command.
2. **State Initialization:** FastAPI creates a new `thread_id` in LangGraph.
3. **Inference Loop:** Swarm executes on AMD Hardware.
4. **Memory Sync:** Pinecone stores the semantic "Dossier."
5. **Notification:** Novu Hub broadcasts to WhatsApp/Telegram.
6. **Live Feed:** Next.js Dashboard receives SSE updates.

## 2. The "Blackboard" Architecture
Instead of linear passing, agents write to a central **State Graph**.
- **Shared State:** `{'findings': [], 'conflicts': [], 'user_impact': True}`.
- **Locking:** Ensures the Analyst doesn't start until the Vetter confirms factuality.

## 3. Resilience Layers
- **Task Retry:** Failed web scrapes are retried with an alternative search provider (Exa vs. Tavily).
- **Fallback Mode:** If the 72B model is under heavy load, the system degrades to a 32B "Quick Response" model for simple queries.