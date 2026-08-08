import pytest, respx, httpx
from app.integrations.job_apis import fetch_arbeitnow
from app.config import settings

@pytest.mark.asyncio
@respx.mock
async def test_fetch_arbeitnow_parses_and_filters():
    respx.get(settings.ARBEITNOW_API_URL).mock(return_value=httpx.Response(200, json={"data": [{"id": 1, "title": "Senior ML Engineer", "company_name": "Zalando", "location": "Berlin, Germany", "description": "Build ML pipelines with PyTorch and LLMs", "tags": ["ml", "python"], "remote": False, "created_at": 1700000000}, {"id": 2, "title": "Frontend Dev", "company_name": "X", "location": "USA", "description": "React", "tags": ["react"], "remote": False, "created_at": 1700000000}]}))
    jobs = await fetch_arbeitnow()
    assert len(jobs) == 1
    assert jobs[0]["title"] == "Senior ML Engineer"