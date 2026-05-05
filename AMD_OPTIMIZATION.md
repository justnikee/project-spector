# 🚀 AMD_OPTIMIZATION.md: Leveraging MI300X Throughput

Project Specter is engineered specifically for the **AMD Instinct™ MI300X** environment. We trade off consumer-grade "efficiency tricks" for enterprise-grade "brute-force intelligence."

## 1. Massive Context Ingestion (The 192GB Edge)
- **Technique:** **Full-Document Saturation.**
- **Details:** While standard RAG systems chunk documents into 500-token pieces, we leverage the **192GB HBM3 memory** to feed entire 256k-token regulatory PDFs directly into the KV cache.
- **Benefit:** Eliminates "Lost in the Middle" context loss, ensuring the Agent understands the legal nuance of a document from start to finish.

## 2. High-Throughput Inference (vLLM + ROCm)
- **Stack:** vLLM v0.6+ with ROCm 6.x support.
- **Optimization:** Utilizes **PagedAttention** to handle concurrent agent requests. 
- **Parallelism:** We run up to 8 parallel Scout-Vetter loops simultaneously on a single MI300X node without degrading latency.

## 3. Quantization Strategy
- **Configuration:** AWQ (4-bit) for the **Qwen 2.5 72B** model.
- **Rationale:** Maintains near-FP16 reasoning accuracy for complex regulatory logic while freeing up VRAM for massive concurrent "Quick Gather" requests.