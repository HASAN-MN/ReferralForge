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