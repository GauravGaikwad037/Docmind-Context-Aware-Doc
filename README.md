# DocMind — Intelligent Document Understanding

DocMind is an academic and enterprise document-intelligence platform built with a SvelteKit frontend, a FastAPI backend, ChromaDB vector storage, `sentence-transformers/all-MiniLM-L6-v2` embeddings, and local Ollama (`qwen2.5:latest`) integration for grounded Retrieval-Augmented Generation (RAG) with source citations.

## Project Structure

```text
Doc_Mind_FY_Project/
├── backend/                  # FastAPI backend, RAG pipeline, and persistent data
│   ├── data/                 # SQLite database (webui.db), uploaded docs, ChromaDB vector_db
│   ├── open_webui/           # Core Python backend application & RAG modules
│   ├── requirements.txt      # Python dependencies
│   ├── start_windows.bat     # Windows backend launcher
│   └── start.sh              # Linux/macOS backend launcher
├── build/                    # Compiled production frontend bundle served by backend
├── docs/
│   └── reports/              # Project audits, validation, and milestone reports
├── evaluation/               # Empirical RAG evaluation dataset, scripts, results & figures
├── scripts/                  # Frontend build helper scripts (Pyodide setup)
├── src/                      # SvelteKit frontend source code
├── static/                   # Static frontend assets (icons, fonts, manifest)
├── CHANGELOG.md              # DocMind release notes
├── LICENSE                   # Upstream Open WebUI license attribution
├── package.json              # Frontend dependencies & build scripts
└── start_docmind.bat         # One-click Windows launcher
```

## Quick Start (Windows)

Run the pre-built application directly:

```bat
start_docmind.bat
```

Open `http://localhost:8080` in your browser.

## Rebuilding Frontend (Optional)

If you modify files in `src/`, reinstall Node dependencies and rebuild `build/`:

```bash
npm install
npm run build
```
