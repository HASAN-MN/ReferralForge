from __future__ import annotations
from langchain_core.language_models import BaseChatModel
from app.config import settings

def get_llm(purpose: str = "draft") -> BaseChatModel:
    model_name = settings.SCORING_MODEL if purpose == "scoring" else settings.DRAFTING_MODEL
    provider = settings.DEFAULT_LLM_PROVIDER
    if provider == "groq" and settings.GROQ_API_KEY:
        try:
            from langchain_groq import ChatGroq
            return ChatGroq(model=model_name, api_key=settings.GROQ_API_KEY, temperature=0.2)
        except Exception: pass
    if provider == "gemini" and settings.GEMINI_API_KEY:
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            return ChatGoogleGenerativeAI(model="gemini-2.0-flash", google_api_key=settings.GEMINI_API_KEY, temperature=0.2)
        except Exception: pass
    from langchain_ollama import ChatOllama
    return ChatOllama(model="llama3.1:8b", base_url=settings.OLLAMA_BASE_URL, temperature=0.2)