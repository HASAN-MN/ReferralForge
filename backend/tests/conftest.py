import pytest, pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.main import app
from app.db.models import Base
from app.deps import get_db

TEST_DB = "sqlite+aiosqlite:///./test.db"
engine = create_async_engine(TEST_DB)
TestSession = async_sessionmaker(engine)

@pytest_asyncio.fixture
async def db_session():
    async with engine.begin() as conn: await conn.run_sync(Base.metadata.create_all)
    async with TestSession() as s: yield s
    async with engine.begin() as conn: await conn.run_sync(Base.metadata.drop_all)

@pytest_asyncio.fixture
async def client(db_session):
    async def override(): yield db_session
    app.dependency_overrides[get_db] = override
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c: yield c
    app.dependency_overrides.clear()