# AI Symptom Triage Assistant

A production-structured MVP web application for clinically cautious symptom triage and care navigation support. Designed for clinics, pharmacies, and telehealth pre-assessment workflows.

**This tool does NOT provide medical diagnoses.** It is a triage and care-navigation support system that helps structure first-line symptom assessment conversations safely and efficiently.

---

## Architecture

The system uses a **three-layer hybrid safety model**:

| Layer | Purpose | Technology |
|---|---|---|
| **A — Deterministic Rules** | Red flags, escalation, contraindication checks, OTC gating | JSON-defined rules, fully auditable |
| **B — Structured Branching** | Follow-up question trees, condition matching | Domain-specific JSON trees |
| **C — Constrained AI** | Summarization, plain-language explanation only | LLM with safety-constrained prompts |

Critical safety decisions (red-flag escalation, disposition assignment) are **never delegated to an LLM**.

---

## Tech Stack

- **Frontend:** React 18 + TypeScript + Vite + Tailwind CSS + Zustand
- **Backend:** Python 3.11+ FastAPI + Pydantic v2
- **AI Layer:** Abstract service with OpenAI provider (optional) + mock fallback
- **Export:** html2canvas + jsPDF (PDF), clipboard API (text), print CSS

---

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- npm or yarn

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# (Optional) Create .env for AI features
echo "TRIAGE_AI_ENABLED=false" > .env

# Start the API server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the dev server (proxies /api to backend)
npm run dev
```

Open http://localhost:5173 in your browser.

### Running Tests

```bash
cd backend
pip install -r requirements.txt
pytest tests/ -v
```

---

## Project Structure

```
symptom-triage-assistant/
├── frontend/                  # React + TypeScript + Tailwind
│   ├── src/
│   │   ├── components/        # UI, intake, assessment, results, summary
│   │   ├── pages/             # Landing, Disclaimer, Intake, Assessment, Results, Summary
│   │   ├── hooks/             # useAssessmentSession, useExport
│   │   ├── stores/            # Zustand state management
│   │   ├── types/             # TypeScript type definitions
│   │   ├── services/          # API client
│   │   └── utils/             # Export utilities, formatters
│   └── ...
├── backend/                   # Python FastAPI
│   ├── app/
│   │   ├── api/               # REST API routes
│   │   ├── engines/           # Triage engines (5 + orchestrator)
│   │   ├── rules/             # JSON clinical rule definitions
│   │   ├── schemas/           # Pydantic data models
│   │   ├── services/          # AI, audit, summary services
│   │   └── prompts/           # LLM prompt templates
│   └── tests/                 # pytest test suite (70+ tests)
├── docs/
│   └── clinical-implementation-guide.md
└── README.md
```

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/api/triage/start` | Start session with patient context + symptoms |
| POST | `/api/triage/answer` | Submit follow-up answers |
| POST | `/api/triage/complete/{id}` | Force-complete session |
| GET | `/api/triage/summary/{id}` | Get exportable consultation summary |
| GET | `/api/health` | Health check |
| GET | `/api/rules/red-flags` | List red-flag rules (admin) |
| GET | `/api/rules/domains` | List symptom domains (admin) |

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `TRIAGE_DEBUG` | `false` | Enable debug mode |
| `TRIAGE_AI_ENABLED` | `false` | Enable LLM-powered explanations |
| `TRIAGE_OPENAI_API_KEY` | `""` | OpenAI API key (required if AI enabled) |
| `TRIAGE_OPENAI_MODEL` | `gpt-4o-mini` | OpenAI model to use |

---

## Clinical Content

The MVP includes seed clinical content for demonstration and development:

- **40+ red-flag rules** covering emergency, urgent, and clinician-review escalation
- **12 symptom domains** with structured follow-up question trees
- **18 condition definitions** with matching criteria
- **13 OTC recommendation templates** with safety gating

**All clinical content is clearly labelled as DEMO/MVP and must be reviewed and validated by a qualified clinical team before any production deployment.**

---

## Safety Disclaimer

This application is for **triage support and informational purposes only**. It does not provide medical diagnoses, prescribe medication, or replace professional clinical judgement. All clinical rule content requires validation by qualified healthcare professionals before production use.

---

## Documentation

See `docs/clinical-implementation-guide.md` for the comprehensive Clinical, Product, Safety, and Implementation Guide covering all 24 specification areas.

---

## License

This project is provided as an MVP reference architecture. Consult with legal and regulatory advisors before any production deployment in a healthcare context.
