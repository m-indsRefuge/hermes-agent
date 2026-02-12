# tests/unit/test_safe_io.py
import pytest
from src.hermes.utils.safe_io import (
    canonicalize_path,
    get_top_n_by_size,
    is_under_allowed_roots,
    list_directory,
)
from src.hermes.config.settings import settings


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


def test_get_top_n_by_size_honors_explicit_allowed_roots(tmp_path):
    allowed_dir = tmp_path / "allowed"
    blocked_dir = tmp_path / "blocked"
    allowed_dir.mkdir()
    blocked_dir.mkdir()

    (allowed_dir / "a.txt").write_text("abc")
    (blocked_dir / "b.txt").write_text("def")

    results = get_top_n_by_size(
        root=str(allowed_dir),
        n=5,
        max_depth=2,
        allowed_roots=[str(allowed_dir)],
    )
    assert isinstance(results, list)

    with pytest.raises(PermissionError):
        get_top_n_by_size(
            root=str(blocked_dir),
            n=5,
            max_depth=2,
            allowed_roots=[str(allowed_dir)],
        )
