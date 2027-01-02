"""FastAPI application entrypoint (starter skeleton)."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.bridge.engine import get_engine_version
from app.config import CORS_ORIGINS

app = FastAPI(
    title="Interactive OS Process & Memory Management Simulator API",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str | None]:
    """Liveness endpoint reporting whether the C engine library is built."""
    return {
        "status": "ok",
        "engine_version": get_engine_version(),
    }
