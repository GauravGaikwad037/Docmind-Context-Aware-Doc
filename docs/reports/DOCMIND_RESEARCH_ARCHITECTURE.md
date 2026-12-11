# DOCMIND — Research Extension Architecture Specification

**Project:** DocMind — Intelligent Document Understanding  
**Stage:** Step 1 — Research Innovation Foundation & Baseline Freeze  
**Status:** IMPLEMENTED (Foundation & Types Only) / BASELINE FROZEN  

---

## 1. Executive Summary & Purpose

DocMind is an intelligent document understanding platform developed as a final-year academic/enterprise document intelligence system. 

The application has successfully completed its professional traditional UI replacement, navigation fixes, and operational baseline validation. Prior to introducing advanced AI research capabilities (such as Adaptive Retrieval, Claim Extraction, Evidence Verification, Conflict Detection, and Evidence Graphs), **Step 1 establishes the structural foundation without altering any existing production or baseline RAG behavior**.

> [!IMPORTANT]
> **Strict Baseline Protection Guarantee:**  
> All research innovation flags default to **OFF (`False`)**. The existing ChromaDB vector store, `all-MiniLM-L6-v2` embeddings, Ollama `qwen2.5:latest` integration, fixed Top-K ($K=4$) retrieval pipeline, and citation attribution mechanisms remain 100% active and unmodified.

---

## 2. Currently Implemented vs. Planned Components

| Component / Layer | Status in Step 1 | Implementation Details |
| :--- | :--- | :--- |
| **Traditional RAG Baseline** | **CURRENTLY IMPLEMENTED** | ChromaDB + `all-MiniLM-L6-v2` + Top-K ($K=4$) + Ollama `qwen2.5:latest`. Tested & frozen. |
| **Document Ingestion & Chunking** | **CURRENTLY IMPLEMENTED** | Standard recursive chunking (1500 chars, 100 overlap). Ingestion for PDF, DOCX, TXT, CSV. |
| **DocMind UI & Navigation** | **CURRENTLY IMPLEMENTED** | Sidebar: `Chats`, `Documents`, `Collections`, `Settings`. New Chat composer. No mock badges. |
| **Research Schema & Types** | **CURRENTLY IMPLEMENTED** | `backend/open_webui/research/types.py`: `ResearchQuery`, `EvidenceItem`, `Claim`, `VerificationResult`, `EvidenceRelationship`, `RetrievalDecision`. |
| **Research Configuration** | **CURRENTLY IMPLEMENTED** | `backend/open_webui/research/config.py`: Environment-controlled feature toggles defaulting to `False`. |
| **Adaptive Retrieval (Dynamic K)** | *PLANNED (Future Step)* | Dynamic depth assessment, query ambiguity classification, multi-hop retrieval. |
| **Claim Extraction & Verification**| *PLANNED (Future Step)* | Atomic factual statement decomposition and premise verification. |
| **Cross-Document Conflict Detection**| *PLANNED (Future Step)* | Contradiction detection across disparate document sources. |
| **Evidence Graph** | *PLANNED (Future Step)* | Node-edge relationship network linking claims to verified source passages. |
| **Autonomous Research Mode** | *PLANNED (Future Step)* | Multi-step agentic planning and evidence ledger synthesis. |

---

## 3. Current Baseline Architecture

```
User Query / Chat Input
         │
         ▼
Open WebUI / DocMind Backend (FastAPI)
         │
         ├──► Embedding Generation (sentence-transformers: all-MiniLM-L6-v2)
         │
         ├──► Vector Search (ChromaDB / SQLite) [Top-K = 4 Baseline]
         │
         ├──► Grounded Context Construction + Verbatim Citations
         │
         ▼
LLM Inference Engine (Ollama: qwen2.5:latest)
         │
         ▼
Streamed Answer with Verified Grounded Citations
```

---

## 4. Research Extension Architecture (Foundational Design)

The research layer sits as a modular extension between query ingestion and final context synthesis. In Step 1, the interfaces and data contracts are codified so future steps can cleanly attach logic without refactoring the core backend.

```
+-------------------------------------------------------------------------+
|                         DocMind Core Backend                            |
+-------------------------------------------------------------------------+
                                   │
                                   ▼
                      [Feature Flag Evaluation]
                   Is RESEARCH_FEATURES_ENABLED?
                                   │
                 ┌─────────────────┴─────────────────┐
                 │ NO (Default)                      │ YES (Future)
                 ▼                                   ▼
      +----------------------+          +----------------------------------+
      | Current Frozen RAG   |          | DocMind Research Innovation Layer|
      | - Fixed K=4          |          | - Query Analysis (ResearchQuery) |
      | - ChromaDB Search    |          | - Adaptive Depth (RetrievalDec)  |
      | - Direct Generation  |          | - Evidence Evaluator (Evidence)  |
      +----------------------+          | - Claim Extractor (Claim)        |
                 │                      | - Conflict Detector (Relation)   |
                 │                      | - Verifier (VerificationResult)  |
                 │                      +----------------------------------+
                 │                                   │
                 └─────────────────┬─────────────────┘
                                   │
                                   ▼
                  Grounded Response & Citation Output
```

---

## 5. Core Data Structures (`open_webui.research.types`)

All structures are implemented using Pydantic models in `backend/open_webui/research/types.py`:

### 5.1 `EvidenceItem`
Represents an individual retrieved passage extracted from a source document.
- `document_id`: Optional identifier of the source file.
- `document_name`: Filename or title (e.g. `docmind_quantum_research_spec.txt`).
- `page`: 1-based page number (where applicable).
- `passage`: Textual chunk content.
- `source_metadata`: Dictionary containing collection name, MIME type, chunk index.
- `retrieval_score`: Similarity score or distance provided by vector index.

### 5.2 `ResearchQuery`
Represents a structured user query formulated for document analysis.
- `query_id`: Unique UUID.
- `text`: Natural language query.
- `context`: Target collections, active document filters, or constraints.
- `created_at`: ISO timestamp.

### 5.3 `Claim`
Represents an extracted atomic proposition to be independently evaluated.
- `claim_id`: Unique UUID.
- `text`: Standalone factual statement.
- `evidence_ids`: References to supporting/contradicting `EvidenceItem` records.
- `status`: Verification state (`unverified`, `verified`, `contradicted`, `uncertain`).

### 5.4 `VerificationResult`
Represents the outcome of validating a claim against grounded evidence.
- `claim_id`: Target claim identifier.
- `status`: Outcome (`verified`, `refuted`, `inconclusive`, `unverified`).
- `supporting_evidence`: List of corroborate `EvidenceItem` instances.
- `contradicting_evidence`: List of refuting `EvidenceItem` instances.
- `confidence_score`: Float between $0.0$ and $1.0$.
- `explanation`: Deterministic rationale.

### 5.5 `EvidenceRelationship`
Defines a semantic directed link between two pieces of evidence (for future Evidence Graph).
- `source_evidence_id`: Originating evidence node.
- `target_evidence_id`: Target evidence node.
- `relation_type`: `supports`, `contradicts`, `supplements`, `duplicate`, `neutral`.
- `description`: Textual summary of relationship.

### 5.6 `RetrievalDecision`
Encapsulates a dynamic retrieval depth determination.
- `requested_k`: Target Top-K count (baseline default: $4$).
- `actual_k`: Number of retrieved items retained ($4$).
- `reason`: Rationale (`baseline_fixed_k`).
- `sufficient`: Boolean indicating if retrieved density meets query needs.

---

## 6. Feature Flags & Configuration (`open_webui.research.config`)

To guarantee absolute safety, all research functionality is guarded behind environment-level feature flags in `backend/open_webui/research/config.py`:

```python
DOCMIND_RESEARCH_FEATURES_ENABLED=false
DOCMIND_ADAPTIVE_RETRIEVAL_ENABLED=false
DOCMIND_CLAIM_VERIFICATION_ENABLED=false
DOCMIND_CONFLICT_DETECTION_ENABLED=false
DOCMIND_RESEARCH_MODE_ENABLED=false
```

When all flags are `false` (default):
- Zero research overhead is incurred.
- No experimental logic intervenes in chat or document querying.
- Standard Open WebUI / DocMind production routes execute purely on the frozen baseline.

---

## 7. Baseline Protection Strategy

1. **Frozen Dependencies:** No new heavyweight libraries (Neo4j, LangChain, AutoGen, CrewAI) installed. All code uses native Python 3.11 and existing Pydantic / FastAPI infrastructure.
2. **Untouched Evaluation Baseline:** The `evaluation/` directory (containing baseline experiment runs, ground truth, questions, and reports) is strictly read-only and preserved.
3. **No UI Contamination:** No premature research UI controls, mock badges, or non-functional buttons are presented to users. The UI remains clean and professional.
4. **Complete Backward Compatibility:** All existing endpoints (`/api/chat/completions`, `/api/v1/files/`, `/api/v1/knowledge/`) maintain identical request/response contracts.

---

## 8. Future Implementation Order (Roadmap)

Following the completion of Step 1, subsequent research capabilities will be developed incrementally:
1. **Step 2: Query Analysis & Complexity Classifier** — Categorizing queries by informational complexity and single-hop vs. multi-hop nature.
2. **Step 3: Adaptive Retrieval Implementation** — Dynamic $K$ selection based on evidence density and semantic coverage.
3. **Step 4: Claim Extraction & Evidence Evaluator** — Breaking model assertions into verifiable units mapped to chunks.
4. **Step 5: Conflict & Contradiction Detection** — Cross-referencing disparate chunks to identify factual conflicts.
5. **Step 6: In-Memory Evidence Graph** — Lightweight topological graph mapping evidence-claim relations.
6. **Step 7: Research Mode Backend & Frontend Integration** — Activating the dedicated research workflow with ledger visualization.
