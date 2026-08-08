import pytest, json
from unittest.mock import AsyncMock, patch
from app.agent.nodes import draft_outreach, route_after_critique

@pytest.mark.asyncio
async def test_draft_outreach_produces_email():
    state = {"candidate": {"name": "Hasan Naqvi", "headline": "AI Engineer", "summary": "Builds agentic RAG", "skills": ["LangGraph", "FAISS"]}, "job": {"title": "ML Engineer", "company": "Zalando", "description": "Build ML systems", "location": "Berlin", "url": "https://x"}, "contact": {"name": "Jane", "role": "EM", "channel": "email"}, "match_analysis": {"score": 0.85, "strengths": ["LangGraph", "RAG"], "gaps": [], "evidence": "Strong fit"}, "drafts": {}, "critique": {"status": "pending", "errors": [], "retries": 0, "log": []}}
    fake_resp = AsyncMock()
    fake_resp.content = json.dumps({"subject": "ML Engineer role", "body": "Hi Jane, ... (150 words)"})
    with patch("app.agent.nodes.get_llm", return_value=AsyncMock(ainvoke=AsyncMock(return_value=fake_resp))):
        out = await draft_outreach(state)
    assert "email_subject" in out["drafts"]
    assert "email_body" in out["drafts"]

def test_route_after_critique_pass(): assert route_after_critique({"critique": {"status": "passed", "retries": 0}}) == "finalize"
def test_route_after_critique_retry(): assert route_after_critique({"critique": {"status": "failed", "retries": 0}}) == "redraft"
def test_route_after_critique_max_retries(): assert route_after_critique({"critique": {"status": "failed", "retries": 1}}) == "finalize"