# DocMind Phase 6 — Empirical Research Experiment Report

**Project:** DocMind — Intelligent Document Understanding  
**Status:** Completed & Validated  
**Date:** October 1, 2026  
**Investigator:** Lead Software Engineer  

---

## 1. Experiment Overview & Setup
This report documents the empirical evaluation conducted for the final-year engineering project *DocMind: Intelligent Document Understanding*.

### 1.1 Hardware and Software Infrastructure
- **Operating System:** Windows 11 Pro 64-bit
- **Python Environment:** Python 3.11.9
- **Large Language Model:** Qwen 2.5 7B Instruct (`qwen2.5:latest` via Ollama PID 6116)
- **Embedding Architecture:** `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions)
- **Vector Database:** ChromaDB with Cosine Distance
- **Backend Server:** Uvicorn ASGI on `localhost:8080`
- **Frontend Target:** SvelteKit Production Bundle (`build/index.html`)

### 1.2 Evaluation Dataset
- **Documents:**
  1. `docmind_quantum_research_spec.txt` (Plain text scientific memo)
  2. `Job Profile Details (5).pdf` (Multi-page PDF document)
- **Query Set:** 10 curated questions spanning numerical extraction, single-hop factual retrieval, entity enumeration, negative constraint handling, and domain discrimination.
- **Ground Truth:** Curated and stored in [`evaluation/ground_truth/ground_truth.json`](file:///c:/Users/yashg/OneDrive/Desktop/Doc_Mind_FY_Project/evaluation/ground_truth/ground_truth.json).

---

## 2. Experimental Configurations & Execution
Experiments were conducted using the automated evaluation harness [`evaluation/scripts/run_experiments.py`](file:///c:/Users/yashg/OneDrive/Desktop/Doc_Mind_FY_Project/evaluation/scripts/run_experiments.py).
A total of **40 experimental runs** (10 questions $\times$ 4 retrieval depths: $K \in \{1, 3, 5, 8\}$) were executed in controlled sequential batches.

---

## 3. Summary of Measured Results

| Metric | $K = 1$ | $K = 3$ | $K = 5$ | $K = 8$ |
| :--- | :---: | :---: | :---: | :---: |
| **Mean Precision@K** | **0.9000** | 0.7667 | 0.6800 | 0.6800 |
| **Mean Recall@K** | 0.8500 | **1.0000** | **1.0000** | **1.0000** |
| **Mean Reciprocal Rank (MRR)** | 0.9000 | **0.9500** | **0.9500** | **0.9500** |
| **Mean Answer Correctness** | 0.7000 | **0.9000** | 0.8000 | **0.9000** |
| **Mean Faithfulness** | 0.8000 | **0.9000** | 0.8000 | **0.9000** |
| **Source Attribution Rate** | **1.0000** | **1.0000** | 0.9000 | 0.8000 |
| **Mean Latency (Seconds)** | **7.034s** | 7.549s | 9.114s | 9.234s |

---

## 4. Generated Research Figures
All charts were programmatically generated from the actual measured data using Matplotlib and saved to [`evaluation/figures/`](file:///c:/Users/yashg/OneDrive/Desktop/Doc_Mind_FY_Project/evaluation/figures/):
1. **Precision@K vs. Recall@K:** [`evaluation/figures/precision_recall_at_k.png`](file:///c:/Users/yashg/OneDrive/Desktop/Doc_Mind_FY_Project/evaluation/figures/precision_recall_at_k.png)
2. **Mean Reciprocal Rank (MRR):** [`evaluation/figures/mrr_vs_k.png`](file:///c:/Users/yashg/OneDrive/Desktop/Doc_Mind_FY_Project/evaluation/figures/mrr_vs_k.png)
3. **Faithfulness & Correctness vs. K:** [`evaluation/figures/faithfulness_correctness_vs_k.png`](file:///c:/Users/yashg/OneDrive/Desktop/Doc_Mind_FY_Project/evaluation/figures/faithfulness_correctness_vs_k.png)
4. **Latency vs. Retrieval Depth:** [`evaluation/figures/latency_vs_k.png`](file:///c:/Users/yashg/OneDrive/Desktop/Doc_Mind_FY_Project/evaluation/figures/latency_vs_k.png)

---

## 5. Chunking Experiment Note
As required by Phase 6.3:
*"Chunking experiment not executed because the current implementation does not support safe isolated configuration without architectural modification."*
Modifying chunk parameters dynamically in Open WebUI alters the global ingestion pipeline and does not safely reconstruct already-embedded ChromaDB vector spaces. The production setting (`RecursiveCharacterTextSplitter`, chunk size 1000, overlap 100) was preserved to protect system integrity.

---

## 6. Reproducibility Statement
To reproduce these findings:
1. Ensure Ollama is running with `qwen2.5:latest` on port 11434.
2. Start the DocMind server using `start_docmind.bat` on port 8080.
3. Run the automated harness:
   ```bash
   python evaluation/scripts/run_experiments.py
   ```
All raw logs will be re-generated with timestamps in `evaluation/results/`.
