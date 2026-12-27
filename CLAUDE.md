# Prelegal Project

## Overview

This is a SaaS product to allow users to draft legal agreements based on templates in the templates directory.
The user can carry out AI chat in order to establish what document they want and how to fill in the fields.
The available documents are covered in the catalog.json file in the project root, included here:

@catalog.json

The current implementation supports AI-assisted drafting of all 11 legal document types via chat.

## Development process

When instructed to build a feature:
1. Use your Atlassian tools to read the feature instructions from Jira
2. Develop the feature - do not skip any step from the feature-dev 7 step process
3. Thoroughly test the feature with unit tests and integration tests and fix any issues
4. Submit a PR using your github tools

## AI design

When writing code to make calls to LLMs, use your Cerebras skill to use LiteLLM via OpenRouter to the `openrouter/nvidia/nemotron-3.5-super-vl:free` model with Cerebras as the inference provider. You should use Structured Outputs so that you can interpret the results and populate fields in the legal document.

There is an OPENROUTER_API_KEY in the .env file in the project root.

## Technical design

The entire project should be packaged into a Docker container.  
The backend should be in backend/ and be a uv project, using FastAPI.  
The frontend should be in frontend/  
The database should use SQLite and be created from scratch each time the Docker container is brought up, allowing for a users table.  
The frontend is statically built (`next build` with `output: "export"`) and served by FastAPI via `StaticFiles(html=True)`.  
There should be scripts in scripts/ for:  
```bash
# Mac
scripts/start-mac.sh    # Start
scripts/stop-mac.sh     # Stop

# Linux
scripts/start-linux.sh
scripts/stop-linux.sh

# Windows
scripts/start-windows.ps1
scripts/stop-windows.ps1
```
Backend available at http://localhost:8000

## Color Scheme
- Accent Yellow: `#ecad0a`
- Blue Primary: `#209dd7`
- Purple Secondary: `#753991` (submit buttons)
- Dark Navy: `#032147` (headings)
- Gray Text: `#888888`

## Implementation Status

### Completed (PREL-4)
- Initial Mutual NDA creator (superseded by PREL-5 chat and PREL-6 multi-document support)

### Completed (PREL-7)
- Docker multi-stage build (Node frontend + Python backend)
- FastAPI backend with SQLite (fresh DB each container start, users table)
- Next.js static export served by FastAPI at localhost:8000
- Fake login screen (passthrough, no real auth)
- Start/stop scripts for Mac, Linux, Windows
- Color scheme aligned to spec

### Completed (PREL-5)
- AI chat replaces the form for Mutual NDA drafting
- Side-by-side layout: chat left, live NDA preview right
- `POST /api/chat` endpoint using LiteLLM with OpenRouter (`nvidia/nemotron-3.5-super-vl:free`)
- JSON schema structured outputs for field extraction
- Deep-merge partial field updates (blank strings coerced to null)
- `docker-compose.yml` passes `.env` via `env_file` for the API key

### Completed (PREL-6)
- All 11 document types supported (Mutual NDA, CSA, Design Partner, SLA, PSA, DPA, Software License, Partnership, Pilot, BAA, AI Addendum)
- Two-phase chat: AI detects document type from conversation, then guides field collection
- Document switching mid-conversation with value carry-over
- Generated cover page preview with key terms and signature blocks
- `GET /api/documents` endpoint returns all document definitions
- `backend/app/documents.py` registry drives schemas, prompts, and validation
- Auto-focus textarea after sending messages
- AI always asks follow-on questions when required fields are missing
- Dead code cleanup: removed NDAChat, NDADocument, NDAForm, and NDA-specific types/lib

### Current API Endpoints
- `POST /api/auth/login` - Upsert user by email, return user info (passthrough, no password)
- `POST /api/chat` - AI chat: takes message history + document type + values, returns reply + field updates + missing fields
- `GET /api/documents` - List all supported document types with field definitions
- `GET /api/health` - Health check

### Key Architecture Decisions
- Docker multi-stage: stage 1 builds frontend with `node:22-slim`, stage 2 runs backend with `uv` on `python3.12-bookworm-slim`
- `LoginRequest` validates name (1-100 chars, stripped) and email (regex, lowercased, max 254)
- `AuthGate` client component wraps layout children; gates all pages behind login form
- `next.config.ts` disables `cacheComponents` and `partialPrefetching` (required for static export in Next.js 16)
- Chat is stateless: browser sends full history each turn, no DB persistence
- Document registry (`documents.py`) defines fields, generates JSON schemas, prompts, and validation per document type
- Two-phase chat: selection schema (detect document type) then drafting schema (per-document fields)
- Server returns defaults + LLM updates merged, so preview shows values immediately
- Follow-up questions enforced server-side when required fields remain missing
- Backend tests use monkeypatched `DB_PATH` and `completion` for isolation (31 tests total)

### Not Yet Implemented
- Real authentication (current login is passthrough)
- Full template rendering (current preview is cover page + key terms only)
- User session persistence across container restarts
