# 🛠 Project Specter: Technical Architecture & Techniques

This document outlines the specific AI engineering techniques and architectural choices used to build the Personal Intelligence Operative (PIO), optimized for the **AMD Instinct™ MI300X** hardware.

---

## 🧠 1. Inference Engine: ROCm + vLLM
*   **Component:** Core Backend LLM Serving
*   **Technique:** **vLLM with PagedAttention on ROCm stack.**
*   **Why:** 
    *   **High Throughput:** vLLM’s PagedAttention allows the swarm to handle multiple concurrent agent requests without bottlenecks.
    *   **AMD Optimization:** Utilizing the ROCm stack ensures the 72B parameter models run with native performance on AMD silicon.
    *   **Precision & Memory:** With 192GB VRAM, we run **Qwen 2.5 (72B)** at high precision while maintaining a massive KV cache for long-context tasks.

---

## 🔗 2. Agentic Framework: Stateful Cyclic Graphs
*   **Component:** Swarm Orchestration (Brain)
*   **Technique:** **LangGraph (Multi-Agent State Management).**
*   **Why:** 
    *   **Self-Correction:** Unlike linear chains, cyclic graphs allow the **Vetter Agent** to send the **Scout Agent** back for more data if it detects a contradiction.
    *   **Persistence:** The "State" of a mission is saved. If an agent hits an error, it can resume from the last successful node.
    *   **Reasoning:** Implements the **ReAct (Reason + Act)** pattern, forcing agents to document their "Thoughts" before taking actions.

---

## 🔍 3. Data Retrieval: Hybrid RAG & Long-Context Ingestion
*   **Component:** Information Gathering (Scout)
*   **Technique:** **Hybrid Search (Vector + BM25) + 128k Context Windows.**
*   **Why:** 
    *   **Structural Accuracy:** Keyword search (BM25) is used for specific regulatory codes (e.g., "EU 2023/1542"), while Vector search handles semantic concepts.
    *   **Context Density:** By utilizing the large memory of the MI300X, we bypass aggressive "chunking." We feed entire 200-page PDFs into the model to preserve legal and technical context.

---

## ⚡ 4. Communication: Async WebSockets & Task Queuing
*   **Component:** Backend-to-Frontend Bridge
*   **Technique:** **FastAPI + Celery/Redis + WebSockets.**
*   **Why:** 
    *   **Non-Blocking UX:** "Deep Missions" are intensive. Asynchronous task queuing ensures the UI remains responsive while the swarm works.
    *   **Live Thought-Stream:** WebSockets stream the agent’s inner monologue to the dashboard, providing the user with real-time "Intelligence Progress."

---

## 📱 5. Delivery: Semantic Summarization
*   **Component:** User Interface & Notifications
*   **Technique:** **Few-Shot Prompting & Template Engineering.**
*   **Why:** 
    *   **CIA Persona:** Using few-shot examples, we train the model to output in a specific "Intelligence Brief" style—concise, evidence-based, and objective.
    *   **Mobile Scannability:** Output is optimized for WhatsApp’s Markdown subset, ensuring bold headers and bullet points are used for maximum readability on small screens.

---

## 📊 Technical Comparison: Specter vs. Standard Bots

| Feature | Standard AI Bot | Project Specter (AMD) |
| :--- | :--- | :--- |
| **Context Handling** | Small chunks (loss of detail) | Full-document ingestion (128k+) |
| **Logic Flow** | One-way (Linear) | Multi-way loops (Cyclic) |
| **Hardware** | Consumer GPU (bottlenecks) | AMD MI300X (High-bandwidth) |
| **Interaction** | Reactive (User must ask) | Proactive (Morning Briefings) |
| **Trust** | "Trust me" | Evidence-backed (Citations) |