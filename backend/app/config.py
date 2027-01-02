"""Environment-driven settings for the FastAPI backend."""

from __future__ import annotations

import os
from pathlib import Path


def _default_lib_path() -> str:
    root = Path(__file__).resolve().parents[2]
    build_dir = root / "engine" / "build"
    candidates = [
        build_dir / "libossim.so",
        build_dir / "libossim.dylib",
        build_dir / "ossim.dll",
        build_dir / "Debug" / "ossim.dll",
        build_dir / "Release" / "ossim.dll",
    ]
    for path in candidates:
        if path.exists():
            return str(path)
    return str(candidates[0])


OSSIM_LIB_PATH: str = os.getenv("OSSIM_LIB_PATH", _default_lib_path())
CORS_ORIGINS: list[str] = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
]
