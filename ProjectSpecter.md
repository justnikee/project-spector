# 🏗 Project Specter: Zero-Bottleneck Tech Stack (2026 Updated)

This stack is optimized for **Applied AI Engineering**, leveraging AMD MI300X throughput and a "Mission-First" multi-channel notification architecture.

---

## 🚀 1. The Heavyweight Backend (The Engine)
*Built for multi-agent swarm orchestration and hardware-level performance.*

| Component | Tool | Rationale |
| :--- | :--- | :--- |
| **Language Models** | **Qwen 2.5 (72B / 32B)** | Industry-leading reasoning & tool-calling; perfect for "CIA-level" vetting. |
| **Inference Server** | **vLLM (ROCm Optimized)** | Native AMD support with PagedAttention; handles 10+ agent inferences in parallel. |
| **Orchestration** | **LangGraph** | Cycle-based state management; allows agents to loop back and re-verify facts. |
| **API Framework** | **FastAPI (Python 3.12+)** | **Winning choice over Go** for direct, zero-latency access to the Python AI ecosystem. |
| **Task Queue** | **Upstash Redis** | Manages asynchronous "Deep Missions" and Cron-based morning briefings. |

---

## 🖥 2. The Command Center (Frontend)
*Built for real-time surveillance visualization and ⌘K interaction.*

| Component | Tool | Rationale |
| :--- | :--- | :--- |
| **Framework** | **Next.js 15** | Server Actions + Partial Prerendering (PPR) for ultra-fast "Command Center" loads. |
| **Styling** | **Tailwind CSS** | Design system consistency with zero runtime CSS performance cost. |
| **Components** | **shadcn/ui + Magic UI** | Bento Grid architecture for isolated domain monitoring (ExportLens, Tech, JDM). |
| **Real-time** | **SSE (Server-Sent Events)** | Streams the "Live Thought Process" of the swarm directly into the dashboard. |

---

## 💾 3. The Intelligence Vault (Data & Memory)
*Built for persistence, hybrid search, and regulatory diffing.*

| Component | Tool | Rationale |
| :--- | :--- | :--- |
| **Vector DB** | **Pinecone (Serverless)** | Low-latency semantic search; maps new info to your project context instantly. |
| **Relational DB** | **Supabase (PostgreSQL)** | Stores "Mission Briefs," persona profiles, and historical intelligence logs. |
| **Search API** | **Tavily AI Search** | Bypasses SEO spam to provide high-signal data for the "Scout" agents. |

---

## 📱 4. Multi-Channel Briefing (The Operative's Reach)
*Built for zero-cost, proactive notifications across all your platforms.*

| Component | Tool | Rationale |
| :--- | :--- | :--- |
| **Infrastructure** | **Novu (Open Source)** | **The Hub:** One API call from FastAPI triggers alerts across all channels below. |
| **Telegram** | **Telegram Bot API** | **100% Free:** Perfect for high-frequency, rich-media intelligence alerts. |
| **WhatsApp** | **Meta Business API** | **Free Tier:** 1,000 service conversations/month; perfect for the main "Daily Brief." |
| **Discord** | **Discord Webhooks** | **Free:** Directs technical signals (GitHub/Tech pulses) to your dev server. |
| **Webhooks** | **Svix** | High-reliability delivery to any secondary external platforms or ExportLens APIs. |

---

## 📐 High-Level Architecture Diagram
[ Swarm: FastAPI + LangGraph ] <---> [ Hardware: AMD MI300X ]
          |
          +------> [ Novu Notification Hub ]
          |               |
          |               +---> WhatsApp (Daily Briefing)
          |               +---> Telegram (Flash Alerts)
          |               +---> Discord (Dev/Tech Pulses)
          |
[ Dashboard: Next.js 15 ] <--- (SSE Real-time Stream)

---

### 💡 Technical Strategy: Why FastAPI over Go?
For this project, **FastAPI** is the performance winner. While Go is faster at raw JSON handling, the **bottleneck in AI is Model I/O**. Using FastAPI allows you to stay "Native" to the AI libraries (LangGraph, vLLM, PyTorch). If you used Go, you would lose milliseconds—and add massive complexity—marshalling data between a Go backend and Python AI workers.

### 💡 Notification Strategy: The "Novu" Advantage
By using **Novu**, you don't have to write custom integration code for each platform. You define a "Notification Workflow" once, and your FastAPI backend simply says: `novu.trigger('daily-brief', user_id, data)`. Novu handles the rest, ensuring your intelligence reaches you wherever you are, for free.