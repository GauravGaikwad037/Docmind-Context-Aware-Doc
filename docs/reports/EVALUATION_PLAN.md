# DocMind Research Evaluation Plan

**Project:** DocMind — Intelligent Document Understanding  
**Authors:** Yash Gadhave & Research Pair Programming System  
**Academic Focus:** Final-Year Engineering Project Evaluation  
**Date:** October 1, 2026  

---

## 1. Research Objectives & Questions
The empirical evaluation of DocMind investigates three core Research Questions (RQs):
- **RQ1 (Retrieval Effectiveness):** How effectively can dense semantic retrieval (`sentence-transformers/all-MiniLM-L6-v2` + ChromaDB) identify relevant passages across heterogeneous user-uploaded documents (plain text specifications vs. multi-page semi-structured PDFs)?
- **RQ2 (Faithfulness & Source Traceability):** How does retrieval-grounded generation with local SLM (`Qwen 2.5 7B`) affect generation faithfulness, citation attribution, and resilience to hallucination when facing missing information or out-of-domain queries?
- **RQ3 (Retrieval Depth & Trade-offs):** How does retrieval depth ($K \in \{1, 3, 5, 8\}$) impact retrieval precision, recall, MRR, generation faithfulness, and end-to-end inference latency?

---

## 2. Benchmark Corpus
The evaluation corpus comprises real-world heterogeneous documents currently stored in DocMind's ChromaDB instance:
1. **Technical Research Specification (`docmind_quantum_research_spec.txt`):** Dense factual technical memorandum containing scientific metrics, numerical constants, names, and cryogenic parameters.
2. **Institutional Placement Document (`Job Profile Details (5).pdf`):** Multi-page PDF containing tabular structures, compensation figures, eligibility rules, and omitted logistic details.

---

## 3. Evaluation Questions & Ground Truth
A benchmark of 10 structured queries spanning 5 cognitive categories has been established:
- **Numerical Facts (Q01, Q02, Q04, Q06):** Exact numeric quantities, units, and currencies (e.g. 482.6 µs, 127 fluxonium qubits, 14.8 mK, INR 350,000).
- **Single-Hop Factual (Q03, Q05, Q07):** Named entities and specific institutional criteria (e.g. Dr. Elena Rostova, Aether-127, B.Tech backlog rules).
- **Entity Enumeration (Q08):** Comprehensive extraction of all distinct roles without speculative inference.
- **Negative Constraint / Omission (Q09):** Evaluating whether DocMind accurately detects and reports unmentioned information (Interview venue/time) rather than hallucinating details.
- **Domain Discrimination (Q10):** Evaluating whether out-of-domain knowledge queries (Capital of Japan) are recognized as absent from the document context.

Ground-truth passages and target answers are stored in [`evaluation/ground_truth/ground_truth.json`](file:///c:/Users/yashg/OneDrive/Desktop/Doc_Mind_FY_Project/evaluation/ground_truth/ground_truth.json) with verbatim text citations.

---

## 4. Evaluation Metrics

### 4.1 Retrieval Metrics
- **Precision@K:** Ratio of retrieved chunks that contain ground-truth relevant evidence to the total number of retrieved chunks ($K$):
  $$\text{Precision}@K = \frac{|\text{Retrieved Relevant Chunks}|}{K}$$
- **Recall@K:** Proportion of ground-truth required evidence passages captured in the retrieved set:
  $$\text{Recall}@K = \frac{|\text{Retrieved Relevant Chunks}|}{|\text{Total Relevant Chunks}|}$$
- **Mean Reciprocal Rank (MRR):** Reciprocal rank of the first relevant chunk:
  $$\text{MRR} = \frac{1}{\text{rank}_1}$$

### 4.2 Generation Metrics
- **Correctness:** Binary/proportional score indicating whether the answer contains all ground-truth facts.
- **Faithfulness:** Proportion of claims in the generated response that can be directly attributed to the retrieved context (penalizing ungrounded hallucinations).
- **Source Traceability:** Verification of whether the generated citation brackets `[1]`, `[2]` map to the true underlying document chunk.

### 4.3 Efficiency Metrics
- **End-to-End Latency:** Wall-clock response time measured in seconds from request dispatch to final token completion.

---

## 5. Controlled Experimental Configurations

### 5.1 Retrieval Depth (Top-K) Study
- Controlled independent variable: Retrieval depth $K \in \{1, 3, 5, 8\}$.
- Queries executed across both documents under identical temperature ($T=0.7$) and context windows.
- Retrieval performed directly against active ChromaDB collections:
  - `file-033c4b10-687e-4407-a8c5-238bd4b88427` (Quantum Spec)
  - `file-9f7cdc25-d5b1-40c4-abaa-12b92a867096` (Job Profile PDF)

### 5.2 Chunking Strategy Inspection & Protocol
- **Production Setting:** `RecursiveCharacterTextSplitter` with `chunk_size = 1000` and `chunk_overlap = 100`.
- **Controlled Ingestion Test:** In accordance with Global Rule 9 and Phase 5.10, production vectors are preserved. An isolated script (`evaluation/scripts/eval_chunking.py`) assesses chunk sizes $\{500, 1000, 1500\}$ in a dedicated temporary evaluation collection to quantify context boundary effects without mutating existing user databases.

---

## 6. Reproducibility & Environment Specification
- **OS:** Windows 11 Pro 64-bit
- **Python:** 3.11.9
- **LLM:** Qwen 2.5 7B Instruct (`qwen2.5:latest` via Ollama v0.11+)
- **Embedding:** `sentence-transformers/all-MiniLM-L6-v2` (384-dimensional dense vectors)
- **Vector Database:** ChromaDB with Cosine Distance
- **Raw Data Artifacts:** Saved in [`evaluation/results/`](file:///c:/Users/yashg/OneDrive/Desktop/Doc_Mind_FY_Project/evaluation/results/) as CSV and JSON.
