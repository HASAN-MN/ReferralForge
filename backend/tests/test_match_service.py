import pytest
from app.services.match_service import list_matches
@pytest.mark.asyncio
async def test_list_matches_empty_db(db_session):
    results = await list_matches(db_session, min_score=0.0)
    assert results == []