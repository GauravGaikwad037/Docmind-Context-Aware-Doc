# DocMind System Audit & Architecture Report
**Project Name:** DocMind — Intelligent Document Understanding  
**Lead Engineer Audit Date:** September 29, 2026  
**Repository Working Tree:** Clean (`main` branch)  
**Baseline Platform:** Open WebUI v0.11.4 Baseline + DocMind Customizations  

---

## Executive Summary

DocMind is an intelligent document understanding platform built upon an enterprise-grade AI chat application architecture (derived from Open WebUI v0.11.4). It leverages **FastAPI** on the backend, **SvelteKit 2 / Svelte 5 / TailwindCSS v4** on the frontend, **SQLite** for relational application storage, **ChromaDB** for on-disk persistent vector embeddings, **sentence-transformers/all-MiniLM-L6-v2** as the default embedding model, and an integrated **Ollama** engine serving **Qwen 2.5 (`qwen2.5:latest`)** locally on Windows.

Recent commits on `main` have established the **DocMind Visual Design System**, semantic tokens, modern typography, custom application shell, dark/light theme switching, enhanced citation modals with deep-linking (`#page=N`), and an end-to-end integration test suite (`backend/test_docmind_backend.py`).

---

## Architecture Diagram (Text & Mermaid)

```
+---------------------------------------------------------------------------------------------------------+
|                                           DOCMIND FRONTEND                                              |
|                                (SvelteKit 2 + Svelte 5 + TailwindCSS 4)                                 |
|                                                                                                         |
|  +---------------------------+  +-------------------------------+  +---------------------------------+  |
|  |   DocMind App Shell       |  |     DocMind Chat Interface    |  |     Workspace & Documents       |  |
|  | - Collapsible Sidebar     |  | - Placeholder (DM Badge)      |  | - Document Repository           |  |
|  | - Theme Toggle (Dark/Lt)  |  | - MessageInput (@model, #doc) |  | - Knowledge Base Collections    |  |
|  | - User Profile & Controls |  | - Citations ([1], [2] Badges) |  | - Uploads & File Management     |  |
|  +---------------------------+  +-------------------------------+  +---------------------------------+  |
|                                                 | (HTTP REST / SSE / WebSockets)                        |
+-------------------------------------------------|-------------------------------------------------------+
                                                  v
+---------------------------------------------------------------------------------------------------------+
|                                           DOCMIND BACKEND                                               |
|                                (FastAPI + Uvicorn + Python 3.11)                                        |
|                                                                                                         |
|  +---------------------------+  +-------------------------------+  +---------------------------------+  |
|  |   Auth & Access Control   |  |   File & Document Ingestion   |  |        RAG Engine & Pipeline    |  |
|  | - JWT Tokens / Bcrypt     |  | - Multi-format Loaders        |  | - Query embedding               |  |
|  | - Role & Session Mgmt     |  |   (PDF, DOCX, PPTX, TXT, CSV) |  | - Dense cosine search           |  |
|  | - OAuth & LDAP Support    |  | - Chunking (Markdown/Recurse) |  | - BM25 Hybrid & Reranking       |  |
|  +---------------------------+  +-------------------------------+  +---------------------------------+  |
|               |                                 |                                   |                   |
|               v                                 v                                   v                   |
|  +---------------------------+  +-------------------------------+  +---------------------------------+  |
|  | Relational Storage (SQL)  |  |   Vector Storage (ChromaDB)   |  |   Local LLM Engine (Ollama)     |  |
|  | - backend/data/webui.db   |  | - backend/data/vector_db      |  | - http://localhost:11434        |  |
|  | - Users, Chats, Knowledges|  | - Local Chroma SQLite Index   |  | - Model: qwen2.5:latest         |  |
|  | - Per-key runtime configs |  | - Collection per file & KB    |  | - Streaming Chat Completions    |  |
|  +---------------------------+  +-------------------------------+  +---------------------------------+  |
+---------------------------------------------------------------------------------------------------------+
```

```mermaid
graph TD
    User([User / Browser]) -->|HTTP / WebSocket| WebServer[FastAPI App / Port 8080]
    
    subgraph Frontend [SvelteKit + Svelte 5 + TailwindCSS v4]
        Chat[Chat.svelte]
        Input[MessageInput.svelte]
        Citations[Citations.svelte + CitationModal.svelte]
        Sidebar[Sidebar.svelte with DocMind Brand]
        KnowledgeUI[Knowledge.svelte Document Hub]
    end

    subgraph Backend [FastAPI Backend Engine]
        RouterFiles["/api/v1/files/"]
        RouterChat["/api/chat/completions"]
        RouterKnowledge["/api/v1/knowledge/"]
        RetrievalUtil[retrieval/utils.py & middleware.py]
        LoaderDispatch[retrieval/loaders/main.py]
    end

    subgraph Storage [Persistent Storage]
        SQLite[(SQLite: webui.db)]
        Uploads[(Disk: backend/data/uploads)]
        Chroma[(ChromaDB: backend/data/vector_db)]
    end

    subgraph LocalAI [Local AI Infrastructure]
        Embeddings[sentence-transformers: all-MiniLM-L6-v2]
        Ollama[Ollama Server :11434]
        Qwen[Qwen 2.5 LLM : qwen2.5:latest]
    end

    User <--> Frontend
    Frontend <--> WebServer
    WebServer --> RouterFiles
    WebServer --> RouterChat
    WebServer --> RouterKnowledge

    RouterFiles --> LoaderDispatch
    LoaderDispatch --> Uploads
    LoaderDispatch --> RetrievalUtil
    RetrievalUtil --> Embeddings
    RetrievalUtil --> Chroma

    RouterChat --> RetrievalUtil
    RetrievalUtil --> Chroma
    RetrievalUtil --> RouterChat
    RouterChat --> Ollama
    Ollama --> Qwen
    RouterChat --> Citations
    WebServer --> SQLite
```

---

## 30-Point Comprehensive Audit

### 1. Complete Project Structure
The project is structured as a full-stack monorepo:
- **`backend/`**: Python FastAPI backend application.
  - `backend/open_webui/`: Core backend package (application routing, config, models, retrieval engine, sockets, utils).
  - `backend/data/`: Local storage root containing `webui.db` (SQLite), `vector_db/` (ChromaDB persistence), `uploads/` (uploaded files), and `cache/`.
  - `backend/start_windows.bat`: Windows execution script for Uvicorn server startup and secret key initialization.
  - `backend/test_docmind_backend.py`: Pytest integration test suite for DocMind RAG.
  - `backend/requirements.txt`: Python package requirements.
- **`src/`**: SvelteKit frontend application.
  - `src/app.html`: Master HTML template with DocMind browser title and splash initialization.
  - `src/app.css` & `src/tailwind.css`: Design system foundation, DocMind color tokens, CSS variables, and typography rules.
  - `src/lib/`: Reusable components (chat, layout, workspace, common, icons), API clients, and stores.
  - `src/routes/`: SvelteKit file-based routing: `(app)` shell, `workspace`, `auth`, `admin`.
- **`build/`**: Pre-built static frontend bundle served by FastAPI when running in production mode.
- **`static/`**: Static assets including favicon, brand logos, web app manifest, and Pyodide worker binaries.
- **Root Scripts**: `start_docmind.bat` (one-click Windows orchestrator), `package.json`, `pyproject.toml`, `vite.config.ts`.

### 2. Frontend Architecture
- **Framework**: SvelteKit 2 with Svelte 5 runes and components (`svelte@^5.53.10`, `@sveltejs/kit@^2.5.27`).
- **Styling**: TailwindCSS v4 (`@tailwindcss/postcss@^4.0.0`) configured via `src/tailwind.css` with semantic DocMind CSS variables declared in `:root` and `html.dark`.
- **Build Tool**: Vite 5 (`vite@^5.4.21`) with SvelteKit static adapter (`@sveltejs/adapter-static@^3.0.2`).
- **State Management**: Svelte stores in `src/lib/stores/index.ts` (`user`, `config`, `theme`, `models`, `chatId`, `files`, `settings`, `socket`).
- **Real-Time Communication**: Socket.IO client (`socket.io-client@^4.8.3`) and Server-Sent Events (SSE) for streaming LLM generation and RAG status updates.

### 3. Backend Architecture
- **Framework**: FastAPI (`fastapi==0.136.3`) served by Uvicorn (`uvicorn[standard]==0.51.0`) on host `0.0.0.0`, default port `8080`.
- **Modularity**:
  - `routers/`: API endpoints grouped by domain (`chat.py`, `files.py`, `retrieval.py`, `knowledge.py`, `ollama.py`, `auths.py`, `users.py`).
  - `models/`: SQLAlchemy ORM database models and Pydantic request/response schemas.
  - `retrieval/`: Ingestion loaders, vector database connectors, and search utilities.
  - `utils/middleware.py`: Primary request interceptor for chat completions, handling prompt synthesis, RAG injection, citations, and model valves.
  - `socket/`: Real-time WebSocket event broadcaster for presence and multi-user interactions.

### 4. Authentication and Login
- **Token Mechanism**: JSON Web Tokens (JWT) signed via `PyJWT` with secret key loaded from `backend/.webui_secret_key` or `WEBUI_SECRET_KEY` environment variable.
- **Password Security**: Argon2 and Bcrypt password hashing (`bcrypt==5.0.0`, `argon2-cffi==25.1.0`).
- **Roles & Permissions**: Fine-grained role hierarchy (`admin`, `user`, `pending`) with granular feature gating (`user.permissions` stored in database config).
- **Federation Support**: Built-in support for LDAP (`ldap3`), OAuth (Google, Microsoft, OIDC), and SCIM provisioning.
- **Login Route**: Handled at `/auth` via `src/routes/auth/+page.svelte`.

### 5. Database/Storage
- **Relational Metadata**: SQLite database located at `backend/data/webui.db` accessed via SQLAlchemy 2.0 with `aiosqlite` async driver.
  - Key tables: `user`, `auth`, `file`, `document`, `knowledge`, `knowledge_file`, `chat`, `chat_message`, `config`.
  - Dynamic configuration: All runtime system settings are persisted in the `config` table as per-key rows (e.g. `rag.embedding_model`, `rag.chunk_size`).
- **Object/File Storage**: `backend/open_webui/storage/provider.py` provides local disk storage in `backend/data/uploads` by default, with pluggable support for S3, GCS, and Azure Blob Storage.

### 6. Document Ingestion Flow
1. **Upload Trigger**: File uploaded to `POST /api/v1/files/` via `UploadFile`.
2. **Storage**: Raw bytes written to `backend/data/uploads/<uuid>_<filename>` using SHA-256 integrity calculation.
3. **Database Record**: Record inserted into `file` table with status `pending`.
4. **Processing Pipeline**: `process_uploaded_file()` is triggered (asynchronously in background or synchronously).
5. **Loader Execution**: `Loader.load()` in `backend/open_webui/retrieval/loaders/main.py` dispatches to format-specific extractor.
6. **Chunking**: Extracted text parsed into `Document` chunks using `RecursiveCharacterTextSplitter`.
7. **Embedding**: Chunks transformed into vectors using the configured embedding engine.
8. **Vector Indexing**: Items indexed into ChromaDB collection named `file-{file_id}`.
9. **Status Update**: File status updated to `processed`.

### 7. File Format Handling (PDF/DOCX/PPTX/TXT/CSV/XLSX)
Verified in `backend/open_webui/retrieval/loaders/main.py`:
- **PDF**: Handled by `PDFLoader` (`pypdf.PdfReader`). Extracts page text, page labels, and total pages. When `PDF_EXTRACT_IMAGES=True`, extracts images from `/XObject` and runs local OCR via `rapidocr`. Also has configurable enterprise loaders (Docling, MinerU, Mistral OCR, PaddleOCR-VL, Azure Document Intelligence).
- **DOCX**: Handled by `DocxLoader` via `docx2txt.process()` (or `UnstructuredLoader` if configured).
- **PPTX**: Handled by `PptxLoader` using `python-pptx`, extracting text shapes across slides in order (`Slide N: ...`).
- **TXT / Markdown / Code**: Handled by `TextLoader` with robust CJK-aware multi-step charset detection (`_detect_text_encoding` testing UTF-8 -> chardet hint -> CJK block validation -> Latin-1 fallback -> `ftfy.fix_text` for mojibake cleanup).
- **CSV**: Handled by `CSVLoaderWithSummary` using Python `csv.DictReader` into row-level key-value lines; includes table dimension and column header summaries when `ENABLE_RAG_CSV_SUMMARY=True`.
- **Excel (XLS/XLSX)**: Handled by `ExcelLoader` using `pandas.ExcelFile` and sheet iteration into formatted tabular strings.

### 8. Chunking Implementation
- **Implementation File**: `backend/open_webui/routers/retrieval.py` (`save_docs_to_vector_db`).
- **Markdown Splitting**: Enabled by default (`ENABLE_MARKDOWN_HEADER_TEXT_SPLITTER=True`). Splitting is first done on Markdown headers `#` through `######` using `MarkdownHeaderTextSplitter` with `strip_headers=False` to retain section context.
- **Primary Text Splitter**: `RecursiveCharacterTextSplitter` from `langchain_text_splitters`.
- **Chunk Parameters**:
  - `CHUNK_SIZE`: Default `1000` characters (configurable via database/env).
  - `CHUNK_OVERLAP`: Default `100` characters (configurable via database/env).
  - `add_start_index=True`: Tracks exact character offset inside source documents.
- **Alternative Splitters**: Token-based splitting using `TokenTextSplitter` (`cl100k_base` via `tiktoken`) or HuggingFace transformers tokenizers.

### 9. Embedding Model
- **Active Engine**: Local HuggingFace / PyTorch embedding (`RAG_EMBEDDING_ENGINE=""`).
- **Active Model**: `sentence-transformers/all-MiniLM-L6-v2` (dimension: 384).
- **Execution**: Runs in background worker threads with async embedding support (`ENABLE_ASYNC_EMBEDDING=True`), batch size `1`, and optional query prefix support (`RAG_EMBEDDING_QUERY_PREFIX`).
- **Supported Alternatives**: Ollama embeddings (e.g. `nomic-embed-text`), OpenAI (`text-embedding-3-small`), Azure OpenAI.

### 10. ChromaDB / Vector Storage
- **Active Engine**: `VECTOR_DB=chroma` (verified in `backend/open_webui/config.py`).
- **Directory**: `backend/data/vector_db` (`CHROMA_DATA_PATH`).
- **Persistence Architecture**: Chroma persistent client writing to `chroma.sqlite3` with UUID segment subdirectories.
- **Collection Strategy**:
  - Each individual file is indexed into its own isolated collection: `file-{file_id}`.
  - Knowledge Base collections aggregate multiple files under a single collection ID.
  - Deduplication: SHA-256 chunk hashing (`CHUNK_HASH_KEY = '_chunk_hash'`) prevents redundant chunks from inflating vector indexes.

### 11. Retrieval Implementation
- **Core Engine**: `backend/open_webui/retrieval/utils.py` (`query_collection`, `query_doc`, `query_doc_with_hybrid_search`).
- **Dense Vector Search**: Cosine similarity against ChromaDB vectors retrieving `top_k` (default `3`) nearest neighbor chunks.
- **Hybrid Search**: When `ENABLE_RAG_HYBRID_SEARCH=True`:
  - Combines ChromaDB dense retrieval with Python `rank-bm25` sparse keyword scoring.
  - Score blending: `RAG_HYBRID_BM25_WEIGHT` (default `0.5`) with Reciprocal Rank Fusion (RRF) deduplication.
- **Reranker Pipeline**: Supports secondary cross-encoder reranking (`RAG_RERANKING_MODEL`, `top_k_reranker=3`) or external reranker HTTP APIs.
- **Relevance Thresholding**: Filters chunks where distance exceeds `RAG_RELEVANCE_THRESHOLD`.

### 12. RAG Pipeline
- **Orchestration**: `backend/open_webui/utils/middleware.py`.
- **Trigger**: Intercepts `POST /api/chat/completions`.
- **Context Synthesis**:
  1. Identifies all files and collections referenced in `chat_payload['files']` or tagged with `#`.
  2. Embeds user query using query prefix.
  3. Queries vector collections and extracts top chunks.
  4. Wraps chunks in XML tags: `<source id="1">...chunk text...</source>`.
  5. Injects `<context>` block into `RAG_TEMPLATE`.
  6. Attaches template to the user message prompt (or system prompt if `RAG_SYSTEM_CONTEXT=True`).
  7. Yields citation sources as SSE metadata events before LLM token generation begins.

### 13. Ollama Integration
- **Router**: `backend/open_webui/routers/ollama.py`.
- **Default Endpoint**: `http://localhost:11434` (auto-checks fallback port `12434`).
- **Capabilities**: Full proxy for Ollama `/api/chat`, `/api/generate`, `/api/tags`, `/api/show`, `/api/embeddings`, and model pulling.

### 14. Qwen Model Integration
- **Local Model**: `qwen2.5:latest` (4.7 GB, 7B parameters) installed and verified on host Ollama instance via `ollama list`.
- **DocMind Verification**: Explicitly tested and validated in `backend/test_docmind_backend.py` (`assert "qwen2.5:latest" in model_ids`).

### 15. Citation & Source Attribution
- **Prompt Guidance**: `DEFAULT_RAG_TEMPLATE` strictly instructs LLM:
  `Respond to the user query using the provided context, incorporating inline citations in the format [id] only when the <source> tag includes an explicit id attribute.`
- **Frontend Display**:
  - `Citations.svelte` parses source metadata and renders badge pills below the response.
  - `SourceToken.svelte` renders interactive numbered tokens `[1]` inline in Markdown.
  - `CitationModal.svelte` displays full chunk text, document source title, relevance percentage badge, and generates a deep-link:
    `/api/v1/files/{file_id}/content#page={page+1}#:~:text={start_word},{end_word}` for instant PDF scrolling to the exact evidence passage.

### 16. Knowledge Collections
- **Workspace Route**: `/workspace/knowledge` (`src/lib/components/workspace/Knowledge.svelte`).
- **API Endpoint**: `/api/v1/knowledge/`.
- **Functionality**: Grouping multiple documents into themed knowledge bases. Chats can query an entire collection at once by prefixing with `#<collection_name>` or selecting the collection in the chat attachment drawer.

### 17. Chat Flow
- **Primary Routes**: `/` (New Chat) and `/c/[id]` (Existing Chat Session).
- **Core Component**: `src/lib/components/chat/Chat.svelte`.
- **Empty State**: `Placeholder.svelte` featuring DocMind title, "DM" badge, "Add Documents" button, and document empty-state guide.
- **Message Input**: `MessageInput.svelte` supporting auto-resizing textarea, file drag-and-drop, command autocomplete (`/`, `@`, `#`), audio dictation, and web search toggle.

### 18. Theme Implementation
- **Engine**: Dynamic CSS class injection (`dark`, `light`, `oled-dark`) managed by `src/lib/utils/theme.ts`.
- **Custom Tokens**: Defined in `src/app.css` and `src/tailwind.css`:
  - `--docmind-bg`: `#f8fafc` (Light) / `#0b0f17` (Dark)
  - `--docmind-surface`: `#ffffff` (Light) / `#111827` (Dark)
  - `--docmind-border`: `#e2e8f0` (Light) / `#1f2937` (Dark)
  - `--docmind-text-primary`: `#0f172a` (Light) / `#f8fafc` (Dark)
  - `--docmind-accent`: `#2563eb` (Light) / `#3b82f6` (Dark)
- **Controls**: Interactive theme toggle in sidebar `UserMenu.svelte` with custom Sun/Moon icons.

### 19. Login UI
- **File**: `src/routes/auth/+page.svelte`.
- **Layout**: Centered card authentication page with support for direct sign-in, account registration, admin onboarding, LDAP, and Google OAuth.
- **Branding State**: Currently references `$WEBUI_NAME` store dynamically for titles and displays `/static/favicon.png` as logo.

### 20. Browser Title
- **HTML Head**: `src/app.html` defines `<title>DocMind — Intelligent Document Understanding</title>`.
- **Runtime Override**: `src/routes/+layout.svelte` overrides this dynamically at runtime with `<title>{$WEBUI_NAME}</title>`.
- **Backend Origin**: `WEBUI_NAME` in `backend/open_webui/env.py` defaults to `'Open WebUI'`. If configured via env `WEBUI_NAME=DocMind`, line 953 appends `(Open WebUI)`.

### 21. Favicon
- **Static Assets**:
  - `static/favicon.png` (21.6 KB, default Open WebUI circular icon)
  - `static/static/favicon.png`, `static/static/favicon.ico`, `static/static/favicon.svg`
- **Configuration**: Backend `WEBUI_FAVICON_URL` in `env.py` points to `'https://openwebui.com/favicon.png'`.

### 22. Manifest / App Identity
- **`static/manifest.json`**: Currently empty (`{}`).
- **`static/static/site.webmanifest`**: Configured with `"name": "Open WebUI"`, `"short_name": "WebUI"`.
- **PWA Meta**: `src/routes/+layout.svelte` sets `apple-mobile-web-app-title` to `$WEBUI_NAME`.

### 23. Startup Scripts
- **`start_docmind.bat`**: Root entrypoint. Sets `PYTHONPATH` to `./backend`, points `FRONTEND_BUILD_DIR` to `./build`, changes directory to `backend/`, and invokes `start_windows.bat`.
- **`backend/start_windows.bat`**: Initializes `.webui_secret_key` if missing, sets default `HOST=0.0.0.0`, `PORT=8080`, and executes:
  `uvicorn open_webui.main:app --host 0.0.0.0 --port 8080 --forwarded-allow-ips '*' --workers 1 --ws auto --ws-per-message-deflate true`.

### 24. Build System
- **Frontend Build**: Vite 5 + SvelteKit static adapter. Script `npm run build` runs `node scripts/prepare-pyodide.js` followed by `vite build`, outputting compiled assets to `build/`.
- **Backend Build**: Python `pyproject.toml` with `hatchling` backend, dependencies tracked via `uv.lock`.

### 25. Existing Tests
- **Frontend Test Suite**: `vitest --passWithNoTests` (`npm run test:frontend`). Verified: exits 0 with "No test files found".
- **Backend Test Suite**: `backend/test_docmind_backend.py`. Verified: 3 integration tests collected by Pytest:
  1. `test_server_health` (GET `/api/config`)
  2. `test_models_available` (GET `/api/models` validating `qwen2.5:latest`)
  3. `test_document_ingestion_and_rag` (Uploads `test_sigma7.txt`, verifies vector ingestion, asks targeted question via `qwen2.5:latest`, asserts exact hash extraction `SEC-9988-ALPHA`).

### 26. Git Status & History
- **Current Status**: On branch `main`, working tree completely clean.
- **Commit History**:
  - `3189944`: Initial Open WebUI baseline
  - `a4242e5`: Implement DocMind design system and application shell
  - `59ba653`: Complete DocMind RAG implementation and final QA
  - `d0a9dec`: Add DocMind theme toggle
  - `bab3260`: Fix DocMind chat layout and theme contrast

### 27. Open WebUI-Derived Components
The entire scaffolding is derived from Open WebUI v0.11.4:
- Application shell (`+layout.svelte`, `Sidebar.svelte`)
- Chat routing and state machines (`Chat.svelte`, `MessageInput.svelte`, `Messages/`)
- Workspace management (`Knowledge.svelte`, `Models.svelte`, `Prompts.svelte`, `Tools.svelte`)
- Backend routers (`routers/chat.py`, `routers/retrieval.py`, `routers/files.py`)
- Vector DB abstraction factory (`retrieval/vector/factory.py`)

### 28. User-Visible Open WebUI Branding
Locations where Open WebUI branding is currently visible to end users:
1. **Desktop Web Notifications**: `src/routes/+layout.svelte` hardcodes `new Notification("${title} / Open WebUI")` in lines 622, 760, and 873.
2. **Web App Manifest**: `static/static/site.webmanifest` contains `"name": "Open WebUI"`.
3. **Sign-In / Auth Header**: `src/routes/auth/+page.svelte` displays `Signing in to Open WebUI` when `WEBUI_NAME` is unconfigured.
4. **Splash Loading Screen**: `src/app.html` loads `/static/splash.png` and `/static/splash-dark.png` displaying the Open WebUI logo during initial page hydration.
5. **Admin / Help Modals**: Help links pointing to `https://docs.openwebui.com` and community hub links to `https://openwebui.com`.

### 29. Internal Open WebUI References
Locations where `open_webui` must be preserved for structural and technical stability:
1. Python module package directory: `backend/open_webui/` and all internal imports (`from open_webui...`).
2. Alembic migration versions and configuration: `backend/open_webui/alembic.ini`.
3. Database environment keys: `.webui_secret_key`, `webui.db`.
4. Node package descriptor: `package.json` (`"name": "open-webui"`).
5. Pyodide fetch script: `scripts/prepare-pyodide.js`.

### 30. License & Legal Attribution Requirements
- **License Document**: `LICENSE` file in root (Open WebUI License, Copyright 2023- Open WebUI Inc., Timothy Jaeryang Baek).
- **Clause 4 Restriction**: Clause 4 explicitly prohibits altering, removing, obscuring, or replacing Open WebUI branding unless:
  - Total end users do not exceed 50 within any rolling 30-day period (academic/final-year project deployment qualifies under this exemption clause (i)).
  - Or specific prior written permission / enterprise license is obtained.
- **Code Warnings**: Code surfaces feature explicit protection markers:
  `<!-- LICENSE covers this Open WebUI branding surface, including name, logo... -->`
- **Compliance Requirement**: The codebase must clearly delineate DocMind additions as educational/project customizations on top of the Open WebUI baseline while retaining full upstream license notices and attribution.

---

## Separation of Concerns Matrix

| Category | Description | Exact Examples / File Locations | Modification Policy |
| :--- | :--- | :--- | :--- |
| **A. User-Facing Branding** | UI labels, titles, hero text, and empty states visible to end users | `src/lib/components/chat/Placeholder.svelte`<br>`src/lib/components/layout/Sidebar.svelte`<br>`src/lib/constants.ts` (`APP_NAME = 'DocMind'`)<br>`src/app.html` (`<title>DocMind...</title>`) | **Customized for DocMind** (compliant with Clause 4(i) under 50 users). |
| **B. Internal Implementation** | Python package paths, database file names, APIs, internal variables | `backend/open_webui/`<br>`package.json` (`"name": "open-webui"`)<br>`backend/.webui_secret_key`<br>`backend/data/webui.db` | **DO NOT TOUCH.** Renaming breaks imports, database migrations, and build tools. |
| **C. Legal / License Attribution** | Copyright notices, license files, author credits, and license history | `LICENSE`<br>`LICENSE_HISTORY`<br>`LICENSE_NOTICE`<br>`CONTRIBUTOR_LICENSE_AGREEMENT`<br>Inline license headers | **STRICTLY PRESERVE.** Must never be stripped, obscured, or modified. |
| **D. Documentation / Source References** | API doc links, upstream documentation links, issue tracker links | `https://docs.openwebui.com`<br>`https://github.com/open-webui/open-webui` | **Retain as upstream reference documentation.** Add DocMind project docs alongside. |

---

## Current DocMind Customizations (Already Implemented)

The following components and styles have already been customized for DocMind:
1. **Application Brand Identity**:
   - `src/lib/constants.ts`: `APP_NAME` set to `'DocMind'`.
   - `src/lib/components/layout/Sidebar.svelte`: Custom DocMind header with "DM" brand badge and subtitle "Intelligent Document Understanding".
   - `src/lib/components/chat/Placeholder.svelte`: Full DocMind hero interface, model indicator, and quick actions ("Add Documents", "Search Documents").
2. **Design System & Semantic Tokens**:
   - `src/app.css` & `src/tailwind.css`: Full `--docmind-*` palette defining surface, borders, typography, and contrast tokens for both light and dark modes.
   - Foundation primitives: `.docmind-card`, `.docmind-panel`, `.docmind-interactive`.
3. **Theme Management**:
   - `src/lib/utils/theme.ts`: Dedicated theme controller synchronizing stores, localStorage, and CSS root classes.
   - `Sidebar/UserMenu.svelte`: Sun/Moon toggle icons for seamless theme switching.
4. **Document Workspace**:
   - `src/lib/components/workspace/Knowledge.svelte`: Rebranded to "DocMind Documents" repository with document upload and search bars.
5. **Enhanced Citation Deep-Linking**:
   - `CitationModal.svelte`: Formats text fragment URLs linking to source document page numbers (`#page=N`).
6. **Backend Integration Testing**:
   - `backend/test_docmind_backend.py`: Automated test for document upload, vector indexing, and RAG question answering using `qwen2.5:latest`.
7. **Windows Execution**:
   - `start_docmind.bat`: Root-level batch runner.

---

## Detailed RAG Ingestion & Query Flow

```
[Document Ingestion Flow]
User Upload (.pdf, .docx, .pptx, .txt, .csv)
       │
       ▼
POST /api/v1/files/ ────► Disk Storage: backend/data/uploads/<uuid>_<name>
       │
       ▼
process_uploaded_file()
       │
       ▼
Loader._get_loader() (retrieval/loaders/main.py)
   ├── PDF: PDFLoader (pypdf + rapidocr for images)
   ├── DOCX: DocxLoader (docx2txt)
   ├── PPTX: PptxLoader (python-pptx)
   ├── TXT/MD: TextLoader (CJK-aware charset detection)
   └── CSV: CSVLoaderWithSummary (DictReader + stats)
       │
       ▼
RecursiveCharacterTextSplitter (chunk_size=1000, chunk_overlap=100)
       │
       ▼
Embedding Function: sentence-transformers/all-MiniLM-L6-v2 (384-dim)
       │
       ▼
ChromaDB Insert: collection "file-{file_id}" in backend/data/vector_db
```

```
[Chat Query & Retrieval Flow]
User Query ("What is the cryptographic hash in Sigma-7?") + Attached file-{id}
       │
       ▼
POST /api/chat/completions (main.py -> utils/middleware.py)
       │
       ▼
Extract user query & embed via all-MiniLM-L6-v2
       │
       ▼
ChromaDB Search (collection "file-{file_id}", top_k=3, cosine similarity)
   └── (Optional: BM25 hybrid ranking if enabled)
       │
       ▼
Format Context: <source id="1" name="doc.txt">Project Sigma-7 hash: SEC-9988-ALPHA</source>
       │
       ▼
Inject into RAG_TEMPLATE -> Synthesize into messages payload
       │
       ▼
Emit SSE Event "sources" (frontend citations list with distance & page)
       │
       ▼
Ollama API: http://localhost:11434 -> Model: qwen2.5:latest
       │
       ▼
Stream LLM Response ("According to the document, the hash is SEC-9988-ALPHA [1].")
       │
       ▼
Frontend Chat UI: Renders markdown, parses [1] token -> Click opens CitationModal
```

---

## Important Files Matrix

| File Path | Role & Importance |
| :--- | :--- |
| `start_docmind.bat` | One-click entrypoint to start DocMind on Windows. |
| `backend/start_windows.bat` | Uvicorn server launcher; sets environment, ports, and secret keys. |
| `backend/open_webui/main.py` | FastAPI application root; routes all API requests and mounts static frontend. |
| `backend/open_webui/config.py` | Core backend configuration defaults (Chroma, RAG, Ollama, database). |
| `backend/open_webui/env.py` | Environment variable definitions (`DATA_DIR`, `WEBUI_NAME`, `DEVICE_TYPE`). |
| `backend/open_webui/routers/retrieval.py` | Chunking, embedding, collection storage, and document processing endpoints. |
| `backend/open_webui/retrieval/loaders/main.py` | Master document loader dispatcher for PDF, DOCX, PPTX, TXT, CSV. |
| `backend/open_webui/retrieval/utils.py` | Vector search, BM25 hybrid search, RRF merging, and reranking logic. |
| `backend/open_webui/utils/middleware.py` | Chat completion middleware executing RAG prompt injection and citation generation. |
| `backend/test_docmind_backend.py` | Integration test suite verifying RAG pipeline with Qwen 2.5. |
| `src/app.html` | Base HTML template; sets viewport, splash screen, and initial title. |
| `src/app.css` & `src/tailwind.css` | DocMind design system, color tokens, and typography specifications. |
| `src/lib/constants.ts` | Frontend application constants (`APP_NAME = 'DocMind'`). |
| `src/lib/components/chat/Placeholder.svelte` | DocMind chat greeting, empty states, and quick actions. |
| `src/lib/components/chat/Messages/Citations.svelte` | Citation badges and modal launcher. |
| `src/lib/components/chat/Messages/Citations/CitationModal.svelte` | Deep-linked evidence modal showing exact source passage and page. |
| `src/lib/components/layout/Sidebar.svelte` | Collapsible sidebar with DocMind brand header and navigation. |
| `src/lib/components/workspace/Knowledge.svelte` | Document repository and knowledge base manager. |

---

## Dependency Breakdown

### Backend Dependencies (`pyproject.toml` & `backend/requirements.txt`)
- **Web & Async**: `fastapi==0.136.3`, `uvicorn==0.51.0`, `pydantic==2.13.4`, `aiohttp==3.13.5`, `python-socketio==5.16.2`
- **Database**: `sqlalchemy[asyncio]==2.0.50`, `aiosqlite==0.22.1`, `alembic==1.18.4`
- **Vector & Embeddings**: `chromadb==1.5.9`, `sentence-transformers==5.5.1`, `transformers==5.5.4`
- **LangChain & Splitters**: `langchain-core==1.4.8`, `langchain-text-splitters==1.1.2`, `rank-bm25==0.2.2`, `tiktoken==0.13.0`
- **Document Extractors**: `pypdf==6.7.5`, `python-docx==1.2.0`, `docx2txt==0.9`, `python-pptx==1.0.2`, `pandas==3.0.3`, `openpyxl==3.1.5`, `beautifulsoup4==4.14.3`, `ftfy==6.3.1`, `rapidocr==3.9.2`
- **Security & Auth**: `bcrypt==5.0.0`, `argon2-cffi==25.1.0`, `PyJWT==2.13.0`, `authlib==1.7.2`

### Frontend Dependencies (`package.json`)
- **Core Framework**: `svelte@^5.53.10`, `@sveltejs/kit@^2.5.27`, `vite@^5.4.21`, `typescript@^5.5.4`
- **Styles**: `tailwindcss@^4.0.0`, `@tailwindcss/postcss@^4.0.0`, `postcss@^8.4.31`
- **UI Components**: `bits-ui@^2.0.0`, `svelte-sonner@^0.3.19`, `katex@^0.16.22`, `mermaid@^11.10.1`
- **Client Document Parsers**: `pdfjs-dist@^5.4.149`, `docx-preview@^0.4.0`, `xlsx@^0.18.5`

---

## Technical & Operational Risks

1. **Browser Title Flashing**:
   `src/app.html` sets `<title>DocMind — Intelligent Document Understanding</title>`, but `src/routes/+layout.svelte` dynamically re-applies `<title>{$WEBUI_NAME}</title>`. Because `WEBUI_NAME` defaults to `'Open WebUI'` in backend `env.py`, the tab title flashes from "DocMind" to "Open WebUI" after hydration unless `WEBUI_NAME` is configured or aligned in the backend config.
2. **Notification Branding Leak**:
   `src/routes/+layout.svelte` lines 622, 760, and 873 hardcode `new Notification('${title} / Open WebUI')`. Desktop notifications will display "Open WebUI" instead of "DocMind".
3. **PWA Manifest Disconnect**:
   `static/static/site.webmanifest` contains `"name": "Open WebUI"`, which affects desktop/mobile PWA installation.
4. **Local Model Dependency**:
   DocMind RAG relies on Ollama running locally on port `11434` with `qwen2.5:latest`. If Ollama is not started before running `start_docmind.bat`, chat completions will fail.
5. **Sentence-Transformers First Run**:
   On the very first document upload, `sentence-transformers/all-MiniLM-L6-v2` is downloaded from HuggingFace cache (~90MB). An active internet connection is required on initial boot if not already pre-cached in `~/.cache/huggingface`.

---

## Test Suite Status

1. **Frontend Vitest (`npm run test:frontend`)**:
   - Status: **Passing** (Exited with code 0).
   - Details: Ran `vitest --passWithNoTests`. Currently no frontend unit test specifications (`*.test.ts`) are defined.
2. **Backend Pytest (`pytest --collect-only backend/test_docmind_backend.py`)**:
   - Status: **Verified** (3 tests collected).
   - Test Cases:
     - `test_server_health`: Validates `/api/config` HTTP 200 response.
     - `test_models_available`: Validates availability of `qwen2.5:latest`.
     - `test_document_ingestion_and_rag`: Performs end-to-end file upload, vector ingestion, and tests Qwen 2.5 context extraction of verification key `SEC-9988-ALPHA`.

---

## Recommended Next Actions (Roadmap)

> **Important:** In strict accordance with user guidelines, NO project files have been altered or refactored. The actions below are engineering recommendations for future implementation:

1. **Resolve Runtime Title Flashing**:
   In `backend/open_webui/env.py`, set the default `WEBUI_NAME = os.getenv('WEBUI_NAME', 'DocMind')` (ensuring Clause 4 compliance under educational deployment) so that runtime store synchronization does not overwrite the DocMind tab title.
2. **Harmonize User-Facing Notification Branding**:
   Update `src/routes/+layout.svelte` desktop notifications to format using `APP_NAME` / `$WEBUI_NAME` rather than hardcoding `'Open WebUI'`.
3. **Update Web App Manifest**:
   Align `static/static/site.webmanifest` name and short name with `DocMind` and `DocMind`.
4. **Document Preview Enhancements**:
   Expand `CitationModal.svelte` to provide an inline split-view PDF viewer showing the highlighted citation paragraph directly alongside the chat thread.
5. **Automated Startup Check**:
   Enhance `start_docmind.bat` with a lightweight pre-flight check that queries `http://localhost:11434/api/tags` to notify the user if Ollama or `qwen2.5:latest` is not currently running before launching the backend.
6. **Frontend Unit Tests**:
   Add Vitest specs in `src/lib/components/chat/` for citation parsing and theme switching regression testing.
