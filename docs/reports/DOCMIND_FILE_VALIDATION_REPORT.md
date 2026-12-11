# DocMind File Validation Report (Week 8–9 Requirement)

**Project:** DocMind — Intelligent Document Understanding  
**Date:** October 8, 2026  
**Milestone:** Week 8–9 Completion — Document & File Type Validation Testing  
**Status:** COMPLETE & VERIFIED  

---

## 1. Executive Summary

As part of the final-year project milestone requirements (Week 8–9), explicit empirical validation and testing of different document and file formats was performed against the active DocMind platform.

The testing evaluated:
- All required primary document types (**PDF**, **DOCX**, **TXT**, **CSV**, **XLSX**, **PPTX**).
- Unsupported file types (**EXE** executable binary and **BIN** raw binary byte stream).
- Malformed and corrupted files (**corrupted PDF** with damaged cross-reference stream).
- Zero-byte invalid files (**empty TXT**).

All tests were performed with real file payloads against the live DocMind backend API (`http://localhost:8080`), tracking both immediate HTTP upload acceptance/rejection and downstream document extraction, chunking, embedding generation, and ChromaDB indexing.

**Outcome:** All 6 required document types successfully processed and indexed into ChromaDB. Corrupted files failed gracefully without server crashes, empty files were rejected synchronously at upload, and unsupported file filtering operates correctly under configuration. **No production code changes were required.**

---

## 2. Supported Formats Discovered From Code

Inspection of the DocMind document ingestion pipeline (`backend/open_webui/routers/files.py` and `backend/open_webui/retrieval/loaders/main.py`) identified the following format support architecture:

### 2.1 Primary Document Loaders
| Extension / MIME Type | Loader Class | Implementation Details |
|---|---|---|
| **.pdf** (`application/pdf`) | `PDFLoader` | Extracts text and layout pages using PyPDF / PyMuPDF. Supports page-level metadata. |
| **.docx** (`application/vnd.openxmlformats-officedocument.wordprocessingml.document`) | `DocxLoader` | Extracts headings, paragraphs, and tables via `python-docx`. |
| **.txt** (`text/plain`) | `TextLoader` | Utilizes `_detect_text_encoding` (fast-path UTF-8, CJK heuristic mapping, and `latin-1` ultimate fallback). |
| **.csv** (`text/csv`) | `CSVLoaderWithSummary` | Uses Python standard `csv.Sniffer` dialect detection, generates structured table schema summaries, and parses rows. |
| **.xlsx**, **.xls** (`application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`) | `ExcelLoader` | Extracts workbook sheets into tabular text representations using `pandas.read_excel`. |
| **.pptx**, **.ppt** (`application/vnd.openxmlformats-officedocument.presentationml.presentation`) | `PptxLoader` | Extracts slide titles, shapes, and text bodies using `python-pptx`. |

### 2.2 Additional Supported Formats
- **Structured Web/Docs:** `.html`, `.htm` (`HTMLLoader`), `.md`, `.markdown`, `.rst`, `.xml` (`TextLoader` / `UnstructuredLoader`).
- **Source Code:** `.py`, `.js`, `.ts`, `.json`, `.c`, `.cpp`, `.h`, `.rs`, `.go`, `.java`, `.sh` (detected via `known_source_ext` and ingested as text).
- **Extended Office & E-Books:** `.doc`, `.odt`, `.msg`, `.epub` (supported via `UnstructuredLoader` when optional unstructured packages are present).

---

## 3. Empirical Test Results

All tests were executed against the live DocMind backend instance. Test payloads were generated and uploaded via authenticated `POST /api/v1/files/?process=true` requests, and downstream asynchronous parsing status was tracked via `GET /api/v1/files/{file_id}`.

### 3.1 Test Results Table

| File Type | Expected | Actual | Status | Message |
|---|---|---|---|---|
| **PDF** | Ingestion & vectorization | Ingested & vectorized | `PASSED` | Upload accepted (HTTP 200), file ID `ffe10ff7-09b1-413c-8a0c-1c875f862068`, processing `completed`. |
| **DOCX** | Ingestion & vectorization | Ingested & vectorized | `PASSED` | Upload accepted (HTTP 200), file ID `40b3f3a1-01ef-452b-9603-0b658a2111c8`, processing `completed`. |
| **TXT** | Ingestion & vectorization | Ingested & vectorized | `PASSED` | Upload accepted (HTTP 200), file ID `d32740ef-3e70-4ccd-a06d-10b563ecb841`, processing `completed`. |
| **CSV** | Ingestion & vectorization | Ingested & vectorized | `PASSED` | Upload accepted (HTTP 200), file ID `1dd23f13-fe66-412b-8ddf-826af9e2c392`, processing `completed`. |
| **XLSX** | Ingestion & vectorization | Ingested & vectorized | `PASSED` | Upload accepted (HTTP 200), file ID `0391d2d2-1285-401c-aee7-afba58e4d3b7`, processing `completed`. |
| **PPTX** | Ingestion & vectorization | Ingested & vectorized | `PASSED` | Upload accepted (HTTP 200), file ID `7e6527d0-7114-4fcf-947c-dc97e4df3c5e`, processing `completed`. |
| **EXE (Whitelisted)** | Rejected at upload | Rejected at upload | `PASSED` | Upload rejected (HTTP 400), detail: `[ERROR: File type exe is not allowed]`. |
| **EXE (Default)** | Dispatched to fallback | Fallback text decode | `OBSERVED` | Upload accepted (HTTP 200), file ID `c8db3514-5b91-42c4-b16d-a6dd49a0eba8`, parsed via fallback `latin-1` `TextLoader`. |
| **BIN (Default)** | Dispatched to fallback | Fallback text decode | `OBSERVED` | Upload accepted (HTTP 200), file ID `b6072c97-d3bc-4b3e-9c1e-f4d2c477a5ec`, parsed via fallback `latin-1` `TextLoader`. |
| **Corrupted PDF** | Handled failure gracefully | Processing failed gracefully | `PASSED` | Upload accepted (HTTP 200), background processing failed with: `Stream has ended unexpectedly`. No server crash. |
| **Empty File (0B)** | Rejected at upload | Rejected at upload | `PASSED` | Upload rejected (HTTP 400), detail: `The content provided is empty. Please ensure that there is text or data present before proceeding.` |

---

## 4. Unsupported-File Behavior

In `backend/open_webui/routers/files.py` (lines 354–363), file extension validation is governed by the configuration setting `rag.file.allowed_extensions`:

```python
allowed_file_extensions = await Config.get('rag.file.allowed_extensions')
if process and allowed_file_extensions:
    allowed_file_extensions = [ext for ext in allowed_file_extensions if ext]
    if file_extension not in allowed_file_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ERROR_MESSAGES.DEFAULT(f'File type {file_extension} is not allowed'),
        )
```

1. **When `rag.file.allowed_extensions` is populated** (e.g., `['pdf', 'docx', 'txt', 'csv', 'xlsx', 'pptx']`):
   - Any uploaded file whose extension is not in the allowed list is immediately rejected at the HTTP layer with:
     `HTTP 400 Bad Request: [ERROR: File type <ext> is not allowed]`.
   - File storage and background worker extraction are never initiated.
   - Tested and verified empirically with `unsupported_program.exe` returning `HTTP 400`.

2. **When `rag.file.allowed_extensions` is unconstrained** (default `[]`):
   - The upload endpoint accepts the file into storage (HTTP 200) and passes it to `_get_loader()`.
   - Since the binary is not an archive, PDF, Office document, or image, `_get_loader()` reaches line 816 (`TextLoader` with `latin-1` fallback).
   - The file is converted into text via byte-level ASCII/Latin-1 representation without raising an unhandled exception.

---

## 5. Invalid and Corrupted File Behavior

The system was tested against two distinct invalid document scenarios:

1. **Zero-Byte File (`empty_document.txt`):**
   - **Upload Endpoint Behavior:** Before storage or queueing, `upload_file_handler` in `files.py` reads file content. When content length is zero, it immediately raises:
     `HTTP 400 Bad Request` with detail: `"The content provided is empty. Please ensure that there is text or data present before proceeding."`
   - **Result:** Successfully blocked at the perimeter. No ghost documents or empty vector entries are created.

2. **Corrupted Document (`corrupted_document.pdf`):**
   - **Upload Endpoint Behavior:** Accepts the upload (HTTP 200) because the file signature and size (>0) appear legitimate.
   - **Extraction Worker Behavior:** Offloaded worker attempts to parse via `PDFLoader` (PyPDF). PyPDF detects a truncated xref table and raises an internal `PdfReadError: Stream has ended unexpectedly`.
   - **Error Handling:** The exception is caught by the background task handler in `backend/open_webui/routers/retrieval.py`. The file record is updated to:
     `data.status: "failed"`
     `data.error: "Stream has ended unexpectedly"`
   - **System Integrity:** The backend server process remains stable; no unhandled threads crashed, and subsequent requests executed normally.

---

## 6. Issues Found & Production Code Changes

- **Validation Bugs Found:** `0` (Zero).
  - The upload endpoint enforces file size boundaries (`FILE_MAX_SIZE`), empty-file detection, and optional extension whitelisting.
  - The document loader dispatch cleanly maps all 6 required document types to appropriate parsing engines (`pdf`, `docx`, `txt`, `csv`, `xlsx`, `pptx`).
  - Parsing exceptions on corrupted files are trapped and reported in file metadata without disrupting daemon execution.
- **Production Code Changes Required:** `NONE`.
  - In strict compliance with instructions, existing working validation code was NOT rewritten.
- **Files Changed:**
  - `DOCMIND_FILE_VALIDATION_REPORT.md` (Created — this report).
  - `backend/test_file_validation.py` (Created — automated test runner).
  - `backend/test_files/` (Created — test documents and structured JSON results).

---

## 7. Regression Testing & Verification

The standard backend regression test suite was executed:
- Command: `python -m pytest backend/test_docmind_backend.py backend/test_research_foundation.py`
- Result: **9 passed, 0 failed** in 48.72s.
  - `test_docmind_backend.py::test_server_health` -> PASSED
  - `test_docmind_backend.py::test_models_available` -> PASSED
  - `test_docmind_backend.py::test_document_ingestion_and_rag` -> PASSED
  - `test_research_foundation.py::test_research_feature_flags_default_to_off` -> PASSED
  - `test_research_foundation.py::test_research_query_schema` -> PASSED
  - `test_research_foundation.py::test_evidence_item_schema` -> PASSED
  - `test_research_foundation.py::test_claim_and_verification_result` -> PASSED
  - `test_research_foundation.py::test_evidence_relationship` -> PASSED
  - `test_research_foundation.py::test_retrieval_decision_baseline_defaults` -> PASSED

---

## 8. Git Status & Freeze

```
On branch main
Untracked files:
  DOCMIND_FILE_VALIDATION_REPORT.md
  backend/test_file_validation.py
  backend/test_files/

git diff: (clean - no modifications to existing code)
```

No existing project code files were touched. The Week 8–9 File Validation requirement is fully satisfied.
