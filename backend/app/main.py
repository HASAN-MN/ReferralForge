from __future__ import annotations
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
import sentry_sdk

from app.config import settings
from app.db.session import engine
from app.db.models import Base
from app.db.vectors import vector_store
from app.api import (
    routes_health, routes_profile, routes_jobs,
    routes_matches, routes_outreach, routes_contacts,
    routes_tracking,
)
from app.core.logging import setup_logging

setup_logging()
log = logging.getLogger("referralforge")

limiter = Limiter(key_func=get_remote_address)

async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded. Please slow down."})

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    vector_store.initialize()
    if settings.SENTRY_DSN and settings.ENV == "production":
        sentry_sdk.init(dsn=settings.SENTRY_DSN, traces_sample_rate=0.1)
    log.info(f"ReferralForge started | env={settings.ENV} | market={settings.TARGET_MARKET}")
    yield
    await engine.dispose()
    log.info("ReferralForge shutdown")

app = FastAPI(
    title=settings.APP_NAME,
    description="Human-in-the-loop AI outreach agent for EU/DACH AI/ML roles",
    version="0.1.0",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_handler)
app.add_middleware(SlowAPIMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes_health.router, prefix="/api/v1", tags=["Health"])
app.include_router(routes_profile.router, prefix="/api/v1/profile", tags=["Profile"])
app.include_router(routes_jobs.router, prefix="/api/v1/jobs", tags=["Jobs"])
app.include_router(routes_matches.router, prefix="/api/v1/matches", tags=["Matches"])
app.include_router(routes_outreach.router, prefix="/api/v1/outreach", tags=["Outreach"])
app.include_router(routes_contacts.router, prefix="/api/v1/contacts", tags=["Contacts"])
app.include_router(routes_tracking.router, prefix="/api/v1/analytics", tags=["Analytics"])