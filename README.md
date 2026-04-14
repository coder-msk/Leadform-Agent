# LeadFormFillerAgent

AI-powered, production-oriented lead form automation platform with a custom React Command Center and Python execution engine.

LeadFormFillerAgent automates end-to-end form operations:
- load leads from CSV/JSON,
- map lead keys to detected form fields,
- fill forms with human-like behavior,
- stream live execution updates,
- and preserve visual proof via screenshot audit trails.

## Product Screenshots

### Interface (Command Center)
![Interface - Command Center](docs/screenshots/interface-command-center.png)

### Empty Lead Form (Before Fill)
![Empty Lead Form](docs/screenshots/empty-lead-form.png)

### Results View (Completed Leads)
![Results - Media Cards](docs/screenshots/results-media-cards.png)

### Visual QA Gallery
![Visual QA Gallery](docs/screenshots/visual-qa-gallery.png)

---

## Tech Stack

### Frontend
- Next.js 16 (Pages Router)
- React 19 + TypeScript
- Tailwind CSS 4
- Papaparse

### Backend
- Python 3.13
- Playwright (async browser automation)
- FastAPI + Uvicorn
- Pydantic v2
- Pandas
- OpenAI SDK (`AsyncOpenAI`)
- python-dotenv

---

## Architecture

```text
Frontend (Next.js)
      |
      | POST /run-agent (SSE stream)
      v
FastAPI Bridge (api_server.py)
      |
      v
LeadFormAgent (Playwright engine)
      |
      +--> status events
      +--> screenshot events
      +--> final result event
      |
      v
docs/screenshots + runtime screenshots/
```

SSE event types:
- `status`
- `screenshot`
- `result`
- `error`
- `done`

---

## Repository Structure

```text
.
├── api_server.py
├── frontend/
│   ├── pages/
│   ├── components/
│   ├── styles/
│   └── README.md
├── lead_form_agent/
│   ├── agent.py
│   ├── form_detector.py
│   ├── field_mapper.py
│   ├── data_loader.py
│   ├── screenshot_manager.py
│   ├── main.py
│   └── requirements.txt
├── docs/
│   └── screenshots/
├── screenshots/
├── test_data/
│   └── leads.csv
├── debug_form.html
└── test_form.html
```

---

## Setup & Run

### 1) Backend Setup

```bash
cd "/Users/salman/Desktop/Machine Learning Projects/Playwright"
python3 -m venv .venv
source .venv/bin/activate
pip install -r lead_form_agent/requirements.txt
PLAYWRIGHT_BROWSERS_PATH=0 playwright install chromium
```

Run API server:

```bash
PLAYWRIGHT_BROWSERS_PATH=0 uvicorn api_server:app --reload --port 8001
```

Health check:

```bash
curl http://127.0.0.1:8001/health
```

### 2) Optional Local Test Form Server

```bash
python -m http.server 8002
```

Use:
- `http://127.0.0.1:8002/debug_form.html`

### 3) Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Use:
- `http://localhost:3000`

---

## API Contract

### `POST /run-agent`

Request body:

```json
{
  "url": "http://127.0.0.1:8002/debug_form.html",
  "lead_data": {
    "first_name": "Jane",
    "last_name": "Doe",
    "email": "jane@example.com"
  },
  "api_key": "sk-...",
  "headless": false,
  "request_delay": 0.3
}
```

Response:
- `text/event-stream` with live status, screenshot, and result events.

---

## Screenshot Analysis (Current Archive)

Current archive: `docs/screenshots`

- Total images in folder: **48**
- Timestamped execution frames: **44**
- Curated showcase images: **4**

Execution frame distribution:
- `page_loaded`: **16**
- `after_fill`: **16**
- `success_state`: **11**
- `error_state`: **1**

Observations:
- Early runs show fill completion without success markers.
- Later runs consistently include success frames.
- One error-state sample is retained for debugging reference.

---

## Production Deployment

Recommended: deploy frontend and backend as separate services behind one reverse proxy.

### Frontend Service
- Build and run:
  - `npm run build`
  - `npm run start`
- Expose via HTTPS

### Backend Service
- Run:
  - `PLAYWRIGHT_BROWSERS_PATH=0 uvicorn api_server:app --host 0.0.0.0 --port 8001`
- Persist screenshot storage to durable volume/object storage

### Reverse Proxy Routes
- `/` -> Next.js
- `/run-agent`, `/health`, `/screenshots` -> FastAPI

### Security & Reliability Checklist
- Restrict CORS to trusted frontend domains
- Add auth/rate limits to `/run-agent`
- Add centralized logging + monitoring
- Add process manager/supervisor for API and frontend services

