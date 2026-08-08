# ⚡ ReferralForge: Dynamic AI Outreach Agent

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-green.svg)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Agentic_AI-purple.svg)](https://langchain-ai.github.io/langgraph/)
[![React](https://img.shields.io/badge/React-18+-cyan.svg)](https://react.dev/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**ReferralForge** is a local-first, agentic web application designed to help job seekers land interviews by automating the discovery, scoring, and drafting of hyper-personalized outreach. 

Unlike rigid, industry-specific tools, ReferralForge is **fully dynamic**: it ingests your CV, extracts your target roles and skills, and intelligently fetches and scores relevant job openings across *any* career sector (AI/ML, HR, Project Management, etc.). Built with a strict **human-in-the-loop** philosophy and **GDPR compliance**, it serves as both a powerful job-hunting tool and a production-grade portfolio piece demonstrating advanced Agentic AI engineering.

---

## 🌟 Key Features

- **📄 Dynamic CV Ingestion:** Parses PDFs to extract your name, skills, and *target roles*, generating vector embeddings for semantic matching.
- **🔍 Intelligent Job Syncing:** Aggregates live job postings from multiple APIs (Arbeitnow, Remotive, Adzuna), dynamically filtering based on *your* extracted profile, not hardcoded keywords.
- **🧠 LangGraph Agent Core:** A stateful, self-correcting state machine that scores matches, researches companies, and drafts outreach, featuring a built-in critique loop to eliminate generic spam.
- **🎯 RAG-Based Matching:** Combines FAISS vector similarity with an LLM rubric to provide "Why you fit" evidence and gap analysis for every role.
- **✍️ Hyper-Personalized Drafts:** Generates tailored emails and LinkedIn notes referencing specific company details and your top matching strengths.
- **🛡️ Human-in-the-Loop & GDPR-Aware:** No autonomous spamming or LinkedIn scraping. Every draft enters a review queue for your approval. Includes consent tracking and automatic opt-out lines.
- **📧 Secure Gmail OAuth:** Sends emails directly from your account with conservative daily rate limits to protect sender reputation.
- **📊 Analytics Funnel:** Tracks the entire journey: Job Sync → AI Match → Draft → Approved → Sent.

---

## 🏗 Architecture

ReferralForge follows a clean, layered architecture designed for reliability, testability, and zero vendor lock-in:

```text
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND (React + Vite)                  │
│  Dashboard · Match List · Draft Review Queue · Contacts CRM     │
└───────────────────────────────┬─────────────────────────────────┘
                                │ REST / JSON
┌───────────────────────────────▼─────────────────────────────────┐
│                   API LAYER (FastAPI + Pydantic)                │
│  Thin routers, validation, rate-limiting, error handling        │
└───────────────────────────────┬─────────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────────┐
│                     SERVICE LAYER (Business Logic)              │
│  Profile · Job Sync · Matching · Outreach · Tracking            │
└───────┬───────────────────────────────┬─────────────────────────┘
        │                               │
┌───────▼──────────────┐    ┌──────────▼─────────────────────────┐
│   AGENT CORE         │    │        INTEGRATIONS                │
│  (LangGraph)         │    │  • LLM Router (Groq/Gemini/Ollama) │
│  score → research →  │    │  • Job APIs (Arbeitnow, Remotive)  │
│  draft → critique →  │    │  • Gmail OAuth API                 │
│  finalize            │    │  • FAISS Vector Store              │
└──────────────────────┘    └────────────────────────────────────┘

### Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| **Backend** | FastAPI (Python 3.11+) | Async, auto-docs, Pydantic validation |
| **Agent** | LangGraph | Stateful, multi-step workflows with self-correction |
| **LLM** | Groq (Llama 3.3 70B) + Gemini + Ollama | Free-tier, routed by task (cheap for scoring, quality for drafts) |
| **Embeddings** | Sentence-Transformers (all-MiniLM-L6-v2) | Local, free, fast |
| **Vector DB** | FAISS | Zero-cost, local semantic search |
| **Database** | SQLite (dev) → PostgreSQL (prod on Neon) | Free tiers, easy migration |
| **Cache/Queue** | Redis (Upstash) | Rate-limiting, background jobs |
| **Frontend** | React + Vite + Tailwind CSS | Fast dev, modern UI |
| **Email** | Gmail API (OAuth2) | Compliant, sends from your account |
| **Testing** | pytest + respx + Playwright | Unit, integration, E2E coverage |
| **CI/CD** | GitHub Actions | Automated linting, testing, deployment |

## 🚀 Installation

### Prerequisites
- Python 3.11+
- Node.js 18+
- Git

### Step-by-Step Setup

#### 1️ Clone the Repository
```bash
git clone https://github.com/Hasan-MN/referralforge.git
cd referralforge


### Backend Setup

cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

### Frontend Setup

cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev

### Configuration

Create a .env file in the backend directory.

# LLM APIs (at least one required)
GROQ_API_KEY=your_groq_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
OLLAMA_BASE_URL=http://localhost:11434

# Job APIs (optional — app gracefully skips if missing)
ADZUNA_APP_ID=your_adzuna_app_id
ADZUNA_APP_KEY=your_adzuna_app_key

# Gmail OAuth (required for sending emails)
GMAIL_CLIENT_ID=your_gmail_client_id
GMAIL_CLIENT_SECRET=your_gmail_client_secret
GMAIL_REDIRECT_URI=http://localhost:8000/api/v1/outreach/gmail/callback

# Database
DATABASE_URL=sqlite+aiosqlite:///./referralforge.db

# Redis (optional for caching/queue)
REDIS_URL=redis://localhost:6379/0

# Application Settings
MAX_DAILY_EMAIL_SENDS=30
MIN_MATCH_SCORE=0.65
TARGET_LOCATION=Germany (All Cities)

### Usage Guide

1. Upload Your CV
Click "Choose File" on the Dashboard
Upload your PDF resume
System extracts: name, skills, target roles, experience
2. Fetch Job Openings
Auto-triggers after CV upload
Pulls relevant jobs from multiple sources
Filters based on YOUR extracted profile (not hardcoded AI/ML only!)
3. Run AI Matching
Click "Run AI Matching"
Agent scores each job against your profile
Generates ranked list with:
Match Score (0-100%)
Key Strengths (why you fit)
Potential Gaps (what's missing)
Evidence (specific reasoning)
4. Generate Personalized Drafts
Go to Matches page
Select a high-scoring job
Choose a contact (or add one in Contacts tab)
Click "Generate Draft"
Agent crafts personalized email/LinkedIn message
5. Review & Send
Go to Review queue
Edit the draft if needed
Click "Approve"
Choose:
Send via Gmail (OAuth-secured)
Copy for LinkedIn (paste manually)
6. Track Analytics
Dashboard shows funnel: Jobs → Matches → Drafts → Sent → Replies
Monitor your reply rate and optimize

### Testing

cd backend

# Run all tests
pytest -v

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test types
pytest tests/test_profile_service.py  # Unit tests
pytest tests/test_agent_nodes.py      # Agent evaluation
