"""Tests for the ctypes loader skeleton (no compiled engine required)."""

import pytest

from app.bridge.engine import EngineNotBuiltError, get_engine_version, load_engine


def test_load_engine_missing_library_raises(tmp_path) -> None:
    missing = tmp_path / "does-not-exist.so"
    with pytest.raises(EngineNotBuiltError):
        load_engine(str(missing))


def test_get_engine_version_returns_none_when_not_built(tmp_path) -> None:
    missing = tmp_path / "does-not-exist.so"
    assert get_engine_version(str(missing)) is None
