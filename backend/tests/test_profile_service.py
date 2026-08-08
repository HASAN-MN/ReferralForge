from app.services.profile_service import parse_profile
def test_parse_profile_extracts_skills():
    text = """Hasan Naqvi\nAI Engineer\nPROFESSIONAL SUMMARY\nBuilds agentic RAG systems with LangGraph and FAISS.\nSKILLS\nLangGraph, FastAPI, PyTorch, AWS\nLeipzig, Germany"""
    profile = parse_profile(text)
    assert profile.name == "Hasan Naqvi"
    assert "LangGraph" in profile.skills
    assert profile.location == "Berlin, Germany"