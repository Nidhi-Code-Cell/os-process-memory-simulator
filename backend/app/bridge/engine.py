"""Minimal ctypes loader skeleton for libossim.

Algorithm bindings are added incrementally starting at TASK.md M-02.
"""

from __future__ import annotations

import ctypes
from pathlib import Path

from app.config import OSSIM_LIB_PATH


class EngineNotBuiltError(RuntimeError):
    """Raised when the compiled C shared library cannot be found."""


def load_engine(lib_path: str | None = None) -> ctypes.CDLL:
    """Load the libossim shared library and bind core metadata symbols."""
    target = Path(lib_path or OSSIM_LIB_PATH)
    if not target.exists():
        raise EngineNotBuiltError(
            f"C engine library not found at {target}. "
            "Build it with: cmake -S engine -B engine/build && cmake --build engine/build"
        )
    lib = ctypes.CDLL(str(target))
    lib.ossim_version.argtypes = []
    lib.ossim_version.restype = ctypes.c_char_p
    return lib


def get_engine_version(lib_path: str | None = None) -> str | None:
    """Return the C engine version string if the library is built, else None."""
    try:
        lib = load_engine(lib_path)
    except EngineNotBuiltError:
        return None
    raw = lib.ossim_version()
    return raw.decode("utf-8") if raw else None
