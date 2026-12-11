# DocMind — Professional UI Replacement, Product Identity & Surface Audit Report

**Project:** DocMind — Intelligent Document Understanding  
**Date:** October 2, 2026  
**Author:** Lead Software Engineer  
**Baseline Version:** Open WebUI v0.11.4 customized into DocMind (Research Edition)  
**Status:** Complete, Validated & Frozen  

---

## 1. UI Redesign Objectives

The objective was to perform a complete, professional user interface replacement and product identity overhaul of DocMind. The final application reflects a serious, deliberate academic and enterprise document-intelligence system rather than a generic consumer chatbot, an AI dashboard template, or an Open WebUI clone.

### Key Tenets:
- **Traditional & Professional:** Clean rectangular geometry, subtle borders (`#E2E8F0`), restrained padding, and structured visual hierarchy.
- **Evidence-Focused:** Citations elevated into first-class grounded evidence dossiers displaying document names, page locations, and verbatim extracted passages.
- **Academic & Research Character:** Dedicated sections for Workspace, Research, and System; terminology aligned with document intelligence and empirical research.
- **Strictly No Flashy AI Tropes:** Zero glowing borders, neon accents, floating blobs, rainbow gradients, glassmorphism, or cartoon/robot graphics.
- **Preserved RAG Baseline:** Absolute preservation of backend routes, Python packages (`backend/open_webui/`), ChromaDB vector store, `all-MiniLM-L6-v2` embeddings, and Qwen 2.5 Ollama integration.

---

## 2. Existing UI Audit

An exhaustive audit of user-facing frontend surfaces was performed prior to modifications and documented in [`DOCMIND_UI_AUDIT.md`](./DOCMIND_UI_AUDIT.md).

| Category | Findings |
| :--- | :--- |
| **App Shell & Rail** | Previously contained consumer chatbot controls (notes, automations, channels). |
| **Authentication** | Contained generic card with rounded-full pill buttons and borderless inputs. |
| **Home / New Chat** | Had prompt suggestion chips and consumer AI greeting copy. |
| **Chat & Composer** | Oversized rounded-full send buttons, rounded chat bubbles. |
| **Citations** | Collapsed pill chips hiding underlying source excerpts. |
| **Knowledge / Documents** | Large cards instead of structured document ledger rows. |

---

## 3. Components Redesigned

Nine core frontend components were methodically overhauled:

1. **Authentication Card (`src/routes/auth/+page.svelte`):**
   - Transformed into a sharp, minimalist enterprise card (`max-w-md`, `border-slate-200 dark:border-slate-800`).
   - Clean "DOCMIND" uppercase brandmark with "Intelligent Document Understanding" subtitle.
   - Structured form inputs with clear borders (`border-slate-300 dark:border-slate-700`) and blue focus rings.
   - Restrained rectangular buttons (`rounded-md`, blue primary accent, subtle hover states).
   - Preserved all credential authentication, LDAP, and OAuth providers.

2. **Workspace Navigation Sidebar (`src/lib/components/layout/Sidebar.svelte`):**
   - Restructured from consumer chatbot rail into a structured enterprise navigation:
     - **Header:** DOCMIND brandmark, product subtitle, and `+ New Chat` action.
     - **Workspace Section:** `Chats`, `Documents` (`/workspace/knowledge`), `Collections` (`/workspace/knowledge`).
     - **Research Section:** `Research Mode` (grounded RAG indicator), `Evidence Ledger`, `Reports`.
     - **System Section:** Direct `Settings` trigger (`showSettings.set(true)`).
     - **History:** Chronological session ledger for document queries.
     - **Footer:** User identity, profile avatar, theme switch (Light/Dark), and account options.

3. **Home & Workspace Greeting (`src/lib/components/chat/Placeholder.svelte`):**
   - Replaced consumer hero with restrained research heading:
     > **Understand your documents.**  
     > *Find evidence. Get grounded answers.*
   - Four practical action buttons:
     - **Upload Document:** Native file selector trigger.
     - **Search Documents:** Instant search across indexed files.
     - **Open Collection:** Direct navigation to document repositories.
     - **Research Mode:** Verification of active grounded RAG retrieval pipeline.
   - Clean rectangular empty state box for unattached files.

4. **User Inquiry Presentation (`src/lib/components/chat/Messages/UserMessage.svelte`):**
   - Eliminated oversized rounded bubble styling.
   - Compact rectangular card (`rounded-lg`, `border-slate-200 dark:border-slate-800`, subtle slate surface).
   - Clean inline edit controls with `rounded-md` buttons.

5. **Research Evidence Dossier (`src/lib/components/chat/Messages/Citations.svelte`):**
   - Elevates citations into a primary evidence ledger.
   - Displays count of grounded documents, clear separation border from model answer.
   - Evidence cards expose document name, page number badge, and verbatim quoted passage in blockquote styling.
   - Interactive modal trigger for deep document passage inspection.

6. **Evidence Passage Modal (`src/lib/components/chat/Messages/Citations/CitationModal.svelte`):**
   - Replaced generic "Content" view with "Relevant Evidence Passage".
   - Structured card with document title, page badge, distance metric, and full verbatim text snippet.

7. **Document Query Composer (`src/lib/components/chat/MessageInput.svelte`):**
   - Replaced pill-shaped chat container with clean rectangular input box (`rounded-lg`, thin slate border).
   - Active send button styled as enterprise blue rectangular button (`rounded-md`, `bg-blue-600 hover:bg-blue-700`).
   - Stop response button styled as clean rectangular red button (`rounded-md`, `bg-red-600 hover:bg-red-700`).
   - Clean attachment management and tool triggers.

8. **Document Repository Ledger (`src/lib/components/workspace/Knowledge.svelte`):**
   - Structured enterprise ledger view for knowledge bases and documents.
   - Search input and filter selectors with clean rectangular borders (`rounded-lg`).
   - Restrained action buttons and sort controls.

9. **Document File Rows (`src/lib/components/workspace/Knowledge/KnowledgeBase/Files.svelte`):**
   - Clean tabular rows with document format badges (PDF, TXT, DOCX), file sizes, upload timestamps, and actions.
   - Sharp rectangular borders (`rounded-lg`, `border-slate-200 dark:border-slate-800`).

---

## 4. Visual System Specification

| Token | Hex Value | Role & Usage |
| :--- | :--- | :--- |
| **Background (Light)** | `#F8FAFC` (`slate-50`) | Primary viewport background |
| **Surface (Light)** | `#FFFFFF` | Cards, sidebars, modals, panels |
| **Background (Dark)** | `#0F172A` (`slate-900`) / `#111827` (`gray-900`) | Dark mode viewport |
| **Surface (Dark)** | `#1E293B` (`slate-800`) / `#111827` | Dark mode cards and panels |
| **Primary Text** | `#0F172A` (`slate-900`) | Main headings, body prose, labels |
| **Secondary Text** | `#475569` (`slate-600`) | Descriptions, metadata, secondary text |
| **Muted Text** | `#64748B` (`slate-500`) | Timestamps, file formats, subheaders |
| **Borders** | `#E2E8F0` (`slate-200`) / `#334155` (`slate-700`) | Containers, dividers, input borders |
| **Primary Accent** | `#2563EB` (`blue-600`) | Action buttons, active badges, link focus |
| **Success** | `#16A34A` (`green-600`) | Active pipeline indicators, confirmation |
| **Warning** | `#D97706` (`amber-600`) | Tool confirmation alerts |
| **Error** | `#DC2626` (`red-600`) | Stop generation, error toasts, deletion |

---

## 5. Navigation Architecture

```
DOCMIND (Desktop App Shell)
├── Sidebar Rail / Collapsible Drawer
│   ├── Brandmark: DOCMIND • Intelligent Document Understanding
│   ├── Action: + New Chat
│   ├── Section: Workspace
│   │   ├── Chats (Active Session / Direct Query)
│   │   ├── Documents (/workspace/knowledge)
│   │   └── Collections (/workspace/knowledge)
│   ├── Section: Research
│   │   ├── Research Mode (Grounded RAG Pipeline Status)
│   │   ├── Evidence Ledger (Global Indexed Passage Search)
│   │   └── Reports (Evaluation Summaries & Analytics)
│   ├── Section: System
│   │   └── Settings (Modal Dialog)
│   ├── Session Ledger (Recent Document Inquiries)
│   └── User Footer (Identity, Status, Theme Toggle, Account)
├── Utilitarian Header
│   ├── Sidebar Toggle
│   ├── Current Session Title
│   └── Model Indicator
└── Main Workspace
    ├── Home Greeting & Quick Actions (Empty State)
    ├── Message Stream (Inquiry Blocks & Research Briefs)
    ├── Grounded Evidence Dossier (Citations & Passages)
    └── Rectangular Document Query Composer
```

---

## 6. Responsive Behavior

Tested and validated across standard viewports:
- **Desktop (1920 × 1080 & 1366 × 768):** Full two-pane layout with persistent collapsible sidebar, central workspace container constrained to comfortable reading widths (`max-w-4xl`), and dual-column evidence grids.
- **Mobile (390 × 844 & 375 × 667):** Responsive slide-out drawer navigation (`MobileSwipePanel`), single-column stacked evidence cards, touch-friendly rectangular buttons, zero horizontal overflow (`overflow-x: hidden`).

---

## 7. Accessibility Checks

- **Form Controls:** Every input on the auth card and composer includes explicit `<label>` elements with associated `for` attributes and ARIA labels.
- **Focus Rings:** High-contrast focus rings (`focus:ring-2 focus:ring-blue-600 focus:outline-hidden`) implemented across all interactive elements.
- **Semantic HTML:** Native `<button>`, `<input>`, `<nav>`, `<aside>`, and `<article>` tags used instead of unstyled click divs.
- **Color Contrast:** WCAG AA compliance verified for text against `#FFFFFF` (Light) and `#111827` (Dark).

---

## 8. Open-WebUI Surface Audit & Differentiation

| Surface | Open WebUI Default | DocMind Redesign |
| :--- | :--- | :--- |
| **Brand Identity** | Open WebUI logo & branding | DOCMIND • Intelligent Document Understanding |
| **Favicon / Browser** | Upstream logo favicon | Custom SVG / PNG DocMind brand icon |
| **Auth Screen** | Rounded-full inputs & buttons | Sharp rectangular enterprise card with slate borders |
| **Sidebar Layout** | Chatbot-first rail with notes & tools | Enterprise sections: Workspace, Research, System |
| **Home Screen** | Consumer suggestions & hero copy | "Understand your documents. Find evidence. Get grounded answers." |
| **User Message** | Rounded chat bubble | Compact, slate-bordered research inquiry card |
| **Assistant Output** | Social thumbs-up/down chat response | Research brief output with structured sections |
| **Citations** | Expandable pill chips | Grounded Evidence Dossier with document titles & quoted passages |
| **Composer** | Giant pill-shaped floating bar | Rectangular document composer with sharp blue send button |
| **Documents Page** | Generic knowledge cards | Tabular document ledger with formats, sizes, and timestamps |

---

## 9. Legal & Attribution Handling

In accordance with Open WebUI License Clause 4(i) (deployments <= 50 users, academic/FY research project):
1. **User-Facing Branding:** Completely replaced with DocMind identity.
2. **Upstream Copyright:** Maintained verbatim in `LICENSE` file (`Copyright (c) 2023- Open WebUI Inc. [Created by Timothy Jaeryang Baek]`).
3. **About Modal:** Retained clear, legibly rendered attribution in `src/lib/components/chat/Settings/About.svelte`:
   - Product: *DocMind v1.0.0 (Research Edition)*
   - Engine: *Core v0.11.4 • Based on Open WebUI Architecture*
   - Upstream links to GitHub, license, and author credits preserved.
4. **No Concealment Tricks:** No `display:none`, `opacity:0`, or off-screen CSS was used for required legal notices.

---

## 10. Functional Regression Testing

The frozen RAG baseline was verified using the automated test suite:

```bash
pytest backend/test_docmind_backend.py
```

### Results:
```
backend/test_docmind_backend.py::test_server_health PASSED             [ 33%]
backend/test_docmind_backend.py::test_models_available PASSED          [ 66%]
backend/test_docmind_backend.py::test_document_ingestion_and_rag PASSED [100%]

================== 3 passed, 3 warnings in 64.31s (0:01:04) ===================
```
- Server health endpoint `/health`: `200 OK`
- Model registry check: Qwen 2.5 Ollama model active
- Ingestion and RAG: Document upload, ChromaDB chunk embedding, semantic retrieval, and generation with grounded citations verified without regressions.

---

## 11. Production Build Result

The static production bundle was built using Vite and SvelteKit adapter:

```bash
node --max-old-space-size=8192 ./node_modules/vite/bin/vite.js build
```

### Result:
- **Build Status:** `Exit Code 0 (Success)`
- **Duration:** 2m 2s
- **Output:** Built cleanly into `build/`
- **Prerender:** Completed static routes without template or syntax errors.

---

## 12. Browser QA Summary

- **URL Tested:** `http://localhost:8080/auth` and `http://localhost:8080/`
- **Viewports Validated:** 1920 × 1080 (Desktop), 1366 × 768 (Laptop), 390 × 844 (Mobile).
- **Authentication:** Admin login verified; credentials submit cleanly to backend session API.
- **Horizontal Overflow:** Verified 0px horizontal scroll on mobile viewports.
- **Console Errors:** No unhandled JavaScript runtime exceptions.

---

## 13. Known Limitations & Next Steps

1. **Research Innovations:** In strict compliance with Section 25, adaptive retrieval, evidence graphs, conflict detection, and autonomous research agents were **not** implemented in this phase.
2. **Evaluations Frozen:** Baseline empirical results in `RESEARCH_RESULTS.md` and `evaluation/` remain untouched and preserved for future comparative benchmarks.
