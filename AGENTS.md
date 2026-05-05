# 🕵️‍♂️ AGENTS.md: Swarm Hierarchy & Protocols

Project Specter operates using a **Supervisor-Subordinate Architecture** with three specialized agent tiers.

## 1. The Supervisor (The Handler)
- **Role:** Orchestrates the mission.
- **Protocol:** Takes the "Mission Brief" from the user, breaks it into tasks, and assigns them to the appropriate operatives.
- **Decision Logic:** Uses **ReAct** (Reason + Act) to verify if the intelligence gathered is sufficient before briefing the user.

## 2. Field Operatives (The Swarm)
### A. The Scout (Search & Retrieval)
- **Tools:** Tavily AI, Exa, GitHub API.
- **Mission:** Navigates the "Clearance Zones" (authorized URLs) to find raw data.
- **Constraint:** Must ignore SEO-sponsored content and prioritize official `.gov`, `.edu`, and technical `.io` domains.

### B. The Vetter (Fact-Checking)
- **Tools:** Cross-reference logic, Hallucination checks.
- **Mission:** Compares the Scout's findings against the **Intelligence Vault** (Vector DB). 
- **Conflict Resolution:** If data contradicts previous briefings, it flags a "High-Priority Delta" for the Analyst.

### C. The Analyst (Impact & Synthesis)
- **Tools:** Multi-modal analysis, Regulatory Diffing.
- **Mission:** Maps raw data to the user's specific business context (e.g., ExportLens). 
- **Output:** Formats the final dossier for WhatsApp and the Command Center.

## 3. Communication Protocols
- **Handoff:** Agents pass state via a **Shared Blackboard System** (Stateful LangGraph).
- **Clearance:** No agent can access external APIs without a valid session token from the Supervisor.