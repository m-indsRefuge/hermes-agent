# tests/unit/test_safe_io.py
import pytest
from src.hermes.utils.safe_io import (
    canonicalize_path,
    is_under_allowed_roots,
    list_directory,
)
from src.hermes.config.settings import settings
import tempfile
import os


def test_canonicalize_and_allowlist(tmp_path):
    # create temp dir and file
    p = tmp_path / "sub"
    p.mkdir()
    f = p / "a.txt"
    f.write_text("hello")
    # override settings for test
    settings.ALLOWED_PATHS = [str(tmp_path)]
    resolved = canonicalize_path(str(f))
    assert is_under_allowed_roots(resolved, settings.ALLOWED_PATHS)
    items = list_directory(str(tmp_path), depth=1)
    assert isinstance(items, list)
