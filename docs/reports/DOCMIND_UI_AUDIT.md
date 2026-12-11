# DocMind UI Architecture & Open-WebUI Surface Audit

**Project:** DocMind — Intelligent Document Understanding  
**Date:** October 2, 2026  
**Auditor:** Lead Software Engineer  
**Objective:** Comprehensive inventory of all user-facing, structural, and internal surfaces across the frontend codebase to guide a complete professional redesign into an enterprise-grade document intelligence platform.

---

## 1. Current UI Architecture

The frontend is built on **SvelteKit** compiling via `@sveltejs/adapter-static` with Vite and TailwindCSS:
- **Root Template (`src/app.html`):** Inlines theme detection, metadata, DocMind title tag, and preloaded branding assets.
- **Root Layout (`src/routes/+layout.svelte`):** Global state hydration, i18n translation engine, desktop notifications, and keybinding management.
- **Application Shell (`src/routes/(app)/+layout.svelte`):** Responsive container mounting:
  - Collapsible Navigation Sidebar (`src/lib/components/layout/Sidebar.svelte`)
  - Primary Workspace Viewport (`<main id="main-content">`)
  - Enterprise Modals (`SettingsModal`, `ChangelogModal`)
- **Primary Chat & Workspace Interface (`src/routes/(app)/+page.svelte` -> `src/lib/components/chat/Chat.svelte`):**
  - Navigation & Model Header (`Navbar.svelte`, `ModelSelector.svelte`)
  - Empty State / Home Greeting (`Placeholder.svelte`)
  - Conversation Stream (`Messages.svelte`, `UserMessage.svelte`, `ResponseMessage.svelte`)
  - Evidence & Source Attribution (`Citations.svelte`, `CitationModal.svelte`)
  - Research Document Composer (`MessageInput.svelte`, `RichTextInput.svelte`)
- **Document & Knowledge Hub (`src/routes/(app)/workspace/knowledge/`):**
  - Knowledge Base Catalog (`src/lib/components/workspace/Knowledge.svelte`)
  - Document & File Browser (`src/lib/components/workspace/Knowledge/KnowledgeBase.svelte`)
- **Authentication Gateway (`src/routes/auth/+page.svelte`):** Direct entry point handling credential login, registration, LDAP, and OAuth flows.

---

## 2. Current Open WebUI-Derived Visible Surfaces

The following UI components and layout structures still exhibit Open WebUI visual patterns and generic consumer-AI aesthetics:

| Surface / Component | File Location | Open WebUI Visual Manifestation |
| :--- | :--- | :--- |
| **Sidebar Rail & Drawer** | `src/lib/components/layout/Sidebar.svelte` | Chat-first layout with consumer chat lists, model pinning sections, channel sections, notes, and automations rather than a clean enterprise document workspace. |
| **Navbar Header** | `src/lib/components/chat/Navbar.svelte` | Floating pill model selector with call buttons, chat controls toggles, and chat share modals reminiscent of consumer chatbots. |
| **Home Greeting / Composer** | `src/lib/components/chat/Placeholder.svelte` | Center hero layout with prompt suggestion tags, model descriptions, and circular action buttons. |
| **Message Bubbles** | `src/lib/components/chat/Messages/UserMessage.svelte` | Consumer-style rounded chat bubbles, floating edit/copy icons on hover. |
| **Assistant Output Presentation** | `src/lib/components/chat/Messages/ResponseMessage.svelte` | Chatbot response stream with floating thumbs up/down feedback, regenerate menus, and speech synthesis triggers. |
| **Source Citation Chips** | `src/lib/components/chat/Messages/Citations.svelte` | Pill-shaped expandable chip list with generic accordion expansion rather than a dedicated research evidence ledger. |
| **Citation Modal** | `src/lib/components/chat/Messages/Citations/CitationModal.svelte` | Generic modal with iframe previews, distance floats, and simple textareas. |
| **Composer Input Box** | `src/lib/components/chat/MessageInput.svelte` | Oversized rounded input bar with audio mic buttons, voice call overlay triggers, and image generator toggles. |
| **Workspace Navigation** | `src/routes/(app)/workspace/+layout.svelte` | Consumer tab bar with Models, Knowledge, Prompts, Tools, and Skills. |
| **Settings Modal** | `src/lib/components/chat/SettingsModal.svelte` | Tabbed dialog with general, interface, audio, and sync-with-community toggles. |

---

## 3. Current DocMind Surfaces

Surfaces that have already received initial DocMind identity customizations during Phase 2:
- **Browser Identity & Favicons:** `static/static/favicon.svg`, `favicon.ico`, `favicon.png`, `apple-touch-icon.png`, `site.webmanifest`, `manifest.json`.
- **Auth Page Initial Styling:** `src/routes/auth/+page.svelte` featuring the DM badge, "DocMind" title, and "Intelligent Document Understanding" subtitle.
- **Home Placeholder Header:** `src/lib/components/chat/Placeholder.svelte` with DocMind greeting and practical quick actions ("Upload Document", "Browse Documents", "Start Chat", "Search Documents").
- **Citation Header:** `src/lib/components/chat/Messages/Citations.svelte` displaying "Sources & Evidence (N Documents)".
- **About Modal:** `src/lib/components/chat/Settings/About.svelte` identifying as DocMind v1.0.0 (Research Edition) with core engine attribution.

---

## 4. Components That Can Be Redesigned Safely

The following components are strictly presentational or UI layout containers. They can be comprehensively restyled, restructured, and given an academic/enterprise character without impacting backend functionality, APIs, or database models:

1. **`src/lib/components/layout/Sidebar.svelte`:**
   - Restructure into structured enterprise navigation:
     - Header: DOCMIND brandmark & title
     - Primary Action: `+ New Chat` (direct document session)
     - Section `Workspace`: Chats, Documents, Collections
     - Section `Research`: Research Mode (informational/ready state), Evidence Ledger, Research Reports
     - Section `System`: Settings, User profile, Theme toggle
2. **`src/routes/auth/+page.svelte`:**
   - Refactor into a clean, traditional enterprise authentication card with crisp borders, subtle slate backgrounds, sharp focus rings, and clear typographic hierarchy.
3. **`src/lib/components/chat/Placeholder.svelte`:**
   - Transition from a consumer AI hero to a serious document intelligence landing:
     - Restrained title: *"Understand your documents. Find evidence. Get grounded answers."*
     - Document upload dropzone / input trigger.
     - Structured action grid (Upload, Search, Collections, Research Mode).
     - Empty state with professional document guidance.
4. **`src/lib/components/chat/Messages/UserMessage.svelte`:**
   - Replace rounded consumer chat bubbles with clean, compact, left-accented inquiry blocks with clear timestamps and crisp borders.
5. **`src/lib/components/chat/Messages/ResponseMessage.svelte`:**
   - Present assistant answers with research-oriented formatting: structured typography, clean section dividers, clear code blocks, and prominent evidence blocks.
6. **`src/lib/components/chat/Messages/Citations.svelte` & `CitationModal.svelte`:**
   - Elevate sources into a first-class **Research Evidence Panel**:
     - Document metadata badge (file type, size, page).
     - Excerpted verbatim evidence in blockquotes.
     - Direct jump to original file content.
7. **`src/lib/components/chat/MessageInput.svelte`:**
   - Refactor composer into a focused research input:
     - Clean rectangular card with thin slate border (`#E2E8F0`).
     - Remove decorative flashy icons (floating sparkles, voice calls).
     - Prominent document attachment button and research options.
8. **`src/lib/components/chat/Navbar.svelte`:**
   - Slim, utilitarian header displaying current document/chat context, model info pill, and sidebar toggle.
9. **`src/lib/components/workspace/Knowledge.svelte` & `KnowledgeBase.svelte`:**
   - Standardize into an enterprise document and collection management ledger with searchable tables, document metadata, and file status indicators.
10. **`src/lib/components/chat/Settings/About.svelte`:**
    - Clean enterprise About dialog detailing DocMind specifications and retaining required attribution.

---

## 5. Components That Must Remain (Backend & Internal Logic)

The following components encapsulate core session management, API integrations, data transformations, and the validated RAG pipeline. Their internal logic and API contracts MUST NOT be broken:
- **`backend/open_webui/`:** Entire Python package structure, endpoints, routers, database models, and Alembic migrations.
- **RAG & Retrieval Infrastructure:** ChromaDB vector storage, `all-MiniLM-L6-v2` embeddings, Top-K retrieval functions, and Qwen 2.5 Ollama integration.
- **`src/lib/apis/`:** All API client wrappers (`chats.ts`, `files.ts`, `knowledge.ts`, `models.ts`, `users.ts`, `auths.ts`).
- **`src/lib/stores/`:** Svelte stores managing reactive application state (`user`, `chats`, `models`, `settings`, `showSidebar`, `config`).
- **`src/lib/utils/`:** Core utility functions, Markdown renderers, and streaming token handlers.

---

## 6. Legal & Attribution Surfaces

In strict adherence to the Open WebUI License:
1. **License Terms (Clause 4(i)):**
   - Licensees are permitted to alter, remove, or replace Open WebUI user-facing branding in deployments where total end users do not exceed fifty (50) within any rolling 30-day period. This academic final-year project operates under this exemption.
2. **Mandatory Retained Attribution (Conditions 1 & 2):**
   - The original copyright notice: `Copyright (c) 2023- Open WebUI Inc. [Created by Timothy Jaeryang Baek]` must be retained in the `LICENSE` file and source code headers.
   - The About modal in the application (`src/lib/components/chat/Settings/About.svelte`) must clearly and legibly state:
     - Product: **DocMind v1.0.0 (Research Edition)**
     - Engine Attribution: *"Core Engine v{WEBUI_VERSION} • Based on Open WebUI Architecture"*
     - Open Source Notice: Direct link to upstream license and credits.
3. **Prohibition of Concealment:**
   - Attribution must never be hidden using `display: none`, `opacity: 0`, off-screen positioning, or zero-contrast text.

---

## 7. Proposed Replacement & Redesign Map

```
CURRENT OPEN WEBUI SURFACE                 PROPOSED DOCMIND ENTERPRISE SURFACE
========================================================================================
Consumer chat sidebar with icons       --> Structured research sidebar (Workspace, Research, System)
Hero AI landing with prompt bubbles   --> Utilitarian document intelligence workspace
Oversized bubble user message          --> Crisp inquiry block with slate borders and metadata
Chatbot answer with social actions     --> Formatted research brief with structured sections
Expandable citation chips              --> Research Evidence Panel with document title & quoted passage
Consumer voice/call action buttons     --> Clean document query composer with attachment support
Floating pill model selector           --> Restrained system status bar
Generic collection grid cards          --> Enterprise document ledger table with metadata
========================================================================================
```

---

## 8. Audit Conclusion
The UI audit confirms that all user-facing surfaces can be completely redesigned into a serious, research-oriented document intelligence platform while strictly preserving the frozen RAG backend, API contracts, and open-source license attributions.
