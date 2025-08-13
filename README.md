# BeamMetrics AI Agents

Full-stack app with FastAPI backend and React + Vite + Tailwind frontend.

## Features
- Agent 1: Document summarizer and Materials/Methods extractor (DOCX export)
- Agent 2: Project folder organizer & summarizer (ZIP export)
- LLM via Groq or Hugging Face (fallback heuristic when no API key)

## Prerequisites
- Python 3.10+
- Node.js 18+

## Setup
1. Copy `.env.example` to `.env` and fill keys if available

### Backend
```bash
cd backend
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open the app at `http://localhost:5173`.

## Environment Variables
- `GROQ_API_KEY`: Groq API key (recommended)
- `HUGGINGFACEHUB_API_TOKEN`: HF Hub token (optional)
- `LLM_PROVIDER`: `groq` or `hf`
- `ALLOWED_ORIGINS`: CORS origins (comma-separated)
- `VITE_API_URL`: Frontend base API URL, e.g. `http://127.0.0.1:8000`

## Notes
- Without API keys, the app uses heuristic fallbacks for summaries/classification.
- Uploaded files are stored under `backend/storage/uploads`.
- Exports are saved under `backend/storage/exports`. 