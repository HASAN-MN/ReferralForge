# ReferralForge

Human-in-the-loop AI outreach agent for landing AI/ML Engineer interviews in DACH/EU.

## Stack
FastAPI · LangGraph · FAISS · React · Vite · Tailwind · Gmail OAuth

## Quickstart

```bash
# 1. Infrastructure
docker-compose up -d redis db

# 2. Backend
cd backend
python -m venv venv && source venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env   # fill in your keys
uvicorn app.main:app --reload --port 8000

# 3. Frontend (new terminal)
cd frontend
npm install
cp ../.env.example .env
npm run dev
```

Open http://localhost:5173

## Workflow
1. Import CV (PDF) → profile + FAISS embedding
2. Sync jobs (Arbeitnow + Remotive) → filtered for AI/ML + DACH/EU
3. Run LangGraph matching → ranked list with "why you fit" evidence
4. Pick match + contact → agent drafts email/LinkedIn note
5. Review → edit → approve → send via Gmail (or copy for LinkedIn)

## Tests
```bash
cd backend && pytest -v
cd frontend && npm run build
```

## Deploy
- Backend → Render.com (root: `backend`)
- Frontend → Vercel (root: `frontend`)
- DB → Neon.tech (free Postgres)
- Redis → Upstash (free)