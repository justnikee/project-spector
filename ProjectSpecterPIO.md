# 🕵️‍♂️ Project Specter: Personal Intelligence Operative (PIO)
**A Multi-Agent Autonomous Intelligence Swarm for the AMD Developer Hackathon.**

## 📌 Project Vision
To build a high-performance, proactive intelligence engine that acts as a "Digital CIA Agent." It monitors specific domains (e.g., Battery Regulations for *ExportLens*, JDM car markets, or backend tech stacks), vets information through a swarm of specialized agents, and delivers actionable "President's Daily Briefs" via WhatsApp and a minimalist Web Dashboard.

---

## 🛠 Phase 1: The Core Swarm Engine (Backend)
*Focus: Orchestration and AMD Hardware Optimization.*

- [ ] **Environment Setup:** Deploy LLMs (Qwen-2.5-7B/72B) on **AMD Developer Cloud** using the **ROCm** stack for high-throughput inference.
- [ ] **Agent Orchestration:** Implement the swarm using **LangGraph** (for stateful cycles) or **CrewAI**.
    - **Scout Agent:** Real-time web surveillance using Tavily/Exa API.
    - **Vetter Agent:** Cross-references findings across multiple sources to ensure accuracy.
    - **Analyst Agent:** Maps data to the User's "Persona Profile" and determines project impact.
- [ ] **Intelligence Memory:** Set up a **Vector Database** (ChromaDB or Pinecone) to store historical briefings and enable "Semantic Diff" (detecting what has changed since the last update).

---

## 🖥 Phase 2: The "Command Center" (Frontend)
*Focus: Minimalist, Enterprise-Grade UI/UX.*

- [ ] **Stack:** Next.js 15, Tailwind CSS, and **shadcn/ui**.
- [ ] **Bento Grid Dashboard:**
    - **PDB Tile:** The "Hero" summary of the day’s most critical signals.
    - **Live Swarm Monitor:** Real-time visualization of agent activity/thinking process.
    - **Domain Tiles:** Categorized feeds for Battery Tech, JDM, and Software Dev.
- [ ] **Interaction Layer:**
    - **⌘K Command Bar:** For ad-hoc "Quick Gather" missions.
    - **WebSockets/SSE:** Real-time streaming of the agent's "Chain of Thought" to the UI.

---

## 📱 Phase 3: The Notification & Scheduling Layer
*Focus: Proactive Delivery & Mobile Interaction.*

- [ ] **Scheduler:** Implement a Cron Job (Upstash/Node-cron) to trigger the "Daily Morning Swarm" at **07:00 AM IST**.
- [ ] **WhatsApp Integration:** 
    - Connect **Twilio WhatsApp API** to the Swarm output.
    - Develop a structured "Daily Digest" template.
    - **Two-Way Sync:** Enable users to reply to WhatsApp messages to trigger deeper "Quick Gather" missions.
- [ ] **Deep Linking:** Ensure every notification leads directly to a detailed "Dossier" on the dashboard.

---

## 🚀 Phase 4: Killer Features (The Winning Edge)
*Focus: Advanced Reasoning & Traceability.*

- [ ] **Evidence Fusion:** All claims in briefings must have hoverable citations linking to the source PDF/URL.
- [ ] **Regulatory Diff:** Specialized logic for *ExportLens* to highlight line-by-line changes in legal documents.
- [ ] **Shadow Tech Monitor:** Automated monitoring of GitHub releases and technical documentation for libraries used in the user's projects.
- [ ] **Mission Briefs:** A setup wizard for users to define "Surveillance Zones" and "Clearance Levels" for their data.

---

## 📊 Technical Requirements Summary
| Component | Technology |
| :--- | :--- |
| **Compute** | AMD Instinct MI300X (via AMD Developer Cloud) |
| **LLM Stack** | Qwen 2.5 / Llama 3.1 via ROCm |
| **Agents** | LangGraph / CrewAI |
| **Frontend** | React, Next.js, shadcn/ui |
| **Database** | Pinecone (Vector), PostgreSQL (Relational) |
| **Communications**| Twilio (WhatsApp), WebSockets |

---

## 📅 Hackathon Milestones
*   **Day 1-3:** Agent logic & AMD Cloud deployment.
*   **Day 4-6:** Dashboard UI & Bento Grid implementation.
*   **Day 7-9:** WhatsApp integration & Scheduling logic.
*   **Day 10:** Testing, Demo Video recording, and Submission.