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
- Login screen (superseded by PREL-8 password auth)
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

### Completed (PREL-8)
- Password-based auth with scrypt hashing and HttpOnly session cookies
- Sign up / sign in screens with form validation and error handling
- Save and resume documents: explicit Save button stores values + chat history
- Sidebar drawer (native `<dialog>`) for browsing saved documents
- Proper dirty tracking with unsaved-changes warnings on navigation/sign-out
- Save race condition guard using generation ref
- Session expiry handling: 401 responses call `expire()` to return to login
- Legal disclaimer in footer and inside document preview
- Document card grid on empty state
- Geist font fix (removed Arial override)
- 55 backend tests (19 auth + 12 saved + 24 chat)

### Current API Endpoints
- `POST /api/auth/signup` - Create user with password, return user info + session cookie
- `POST /api/auth/login` - Authenticate user, return user info + session cookie
- `POST /api/auth/logout` - Clear session cookie and delete server session
- `GET /api/auth/me` - Return current user from session cookie
- `POST /api/chat` - AI chat: takes message history + document type + values, returns reply + field updates + missing fields
- `GET /api/documents` - List all supported document types with field definitions
- `GET /api/saved-documents` - List saved documents for current user
- `POST /api/saved-documents` - Save a new document draft
- `GET /api/saved-documents/{id}` - Get a saved document by ID
- `PUT /api/saved-documents/{id}` - Update a saved document
- `GET /api/health` - Health check

### Key Architecture Decisions
- Docker multi-stage: stage 1 builds frontend with `node:22-slim`, stage 2 runs backend with `uv` on `python3.12-bookworm-slim`
- Password hashing: `hashlib.scrypt` with random salt, timing-safe verification with dummy hash for unknown emails
- Session management: `secrets.token_urlsafe(32)` token, SHA-256 hash stored in DB, raw token in HttpOnly cookie
- `AuthGate` wraps layout children; `AuthForm` is a separate component that remounts on sign-out (clears form state)
- `AuthProvider` React context manages auth state (`loading`/`anonymous`/`authenticated`)
- `next.config.ts` disables `cacheComponents` and `partialPrefetching` (required for static export in Next.js 16)
- Chat is stateless: browser sends full history each turn, no DB persistence for chat
- Saved documents store values + messages in SQLite, scoped by user_id
- Document registry (`documents.py`) defines fields, generates JSON schemas, prompts, and validation per document type
- Two-phase chat: selection schema (detect document type) then drafting schema (per-document fields)
- Server returns defaults only for empty fields, preserving user-customized values
- Follow-up questions enforced server-side when required fields remain missing
- Backend tests use monkeypatched `DB_PATH` and `completion` for isolation (55 tests total)

### Not Yet Implemented
- Full template rendering (current preview is cover page + key terms only)
- User session/data persistence across container restarts (SQLite resets on restart)
- Chat endpoint auth protection (currently open)
