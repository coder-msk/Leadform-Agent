# LeadFormFillerAgent Command Center (Frontend)

Premium React dashboard for running and monitoring AI-powered lead form automation.

This frontend is the operator cockpit for `LeadFormFillerAgent`.  
It connects to the Python FastAPI backend over SSE to stream:
- real-time agent thought process,
- live screenshot captures,
- final form-fill results.

---

## Product Screenshots

### 1) Interface (Command Center)

![Interface - Command Center](../docs/screenshots/interface-command-center.png)

### 2) Empty Lead Form (Before Execution)

![Empty Lead Form](../docs/screenshots/empty-lead-form.png)

### 3) Results View (Completed Leads)

![Results - Media Cards](../docs/screenshots/results-media-cards.png)

### 4) Visual QA Gallery

![Visual QA Gallery](../docs/screenshots/visual-qa-gallery.png)

---

## Key Features

- Modern, production-ready Next.js + TypeScript architecture
- Premium dashboard UI with operator-focused layout
- CSV/JSON lead upload and client-side parsing
- Real-time execution logs from backend SSE stream
- Metrics for total leads, success count, error rate, model usage
- Results explorer and Visual QA screenshot gallery

---

## Tech Stack

- Next.js 16 (Pages Router)
- React 19
- TypeScript
- Tailwind CSS 4
- Papaparse (CSV parser)
- Native SSE stream parsing via `fetch` + `ReadableStream`

---

## Frontend Architecture

```text
pages/
  index.tsx        # Main command center page
components/
  layout/          # Sidebar, Header
  ui/              # Button, Card, Input, MetricsCard, etc.
styles/
  globals.css      # Global theme + utilities
```

The frontend sends `POST /run-agent` requests and consumes streamed SSE events:
- `status`
- `screenshot`
- `result`
- `error`
- `done`

---

## Environment Configuration

Create `frontend/.env.local`:

```bash
NEXT_PUBLIC_API_BASE=http://localhost:8001
```

---

## Local Development

### 1) Install frontend dependencies

```bash
cd frontend
npm install
```

### 2) Run frontend

```bash
npm run dev
```

Open:
- [http://localhost:3000](http://localhost:3000)

---

## Backend Requirement (for full functionality)

This frontend needs the backend API running.

From repo root:

```bash
cd "/Users/salman/Desktop/Machine Learning Projects/Playwright"
source .venv/bin/activate
PLAYWRIGHT_BROWSERS_PATH=0 uvicorn api_server:app --reload --port 8001
```

Optional local debug form host:

```bash
python -m http.server 8002
```

---

## Build & Production

### Build frontend

```bash
npm run build
```

### Start production frontend

```bash
npm run start
```

---

## Deployment Guide

Recommended setup: deploy frontend and backend as separate services behind one reverse proxy.

### Frontend Service
- Deploy this Next.js app (`npm run build` + `npm run start`)
- Expose over HTTPS

### Backend Service
- Deploy FastAPI (`uvicorn api_server:app --host 0.0.0.0 --port 8001`)
- Ensure Playwright browser binaries are installed with `PLAYWRIGHT_BROWSERS_PATH=0`

### Reverse Proxy Routing
- `/` -> Next.js frontend
- `/run-agent`, `/health`, `/screenshots` -> FastAPI backend

### Production Hardening
- Restrict CORS to production frontend domain
- Add auth/rate limiting for `/run-agent`
- Use persistent storage for screenshots
- Add centralized logging + monitoring

---

## Scripts

- `npm run dev` - start local dev server
- `npm run lint` - lint codebase
- `npm run build` - create production build
- `npm run start` - run production server
