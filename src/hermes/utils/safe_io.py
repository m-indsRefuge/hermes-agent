# src/hermes/utils/safe_io.py
from pathlib import Path
from typing import Iterable, Tuple, List, Dict, Optional, AsyncIterator
import aiofiles

from ..config.settings import settings


def canonicalize_path(p: str) -> Path:
    """Resolve a path to an absolute canonical Path, resolving symlinks."""
    pth = Path(p)
    # convert relative -> absolute; resolve() will raise for invalid paths in some cases
    abs_p = pth.expanduser().resolve()
    return abs_p


def is_under_allowed_roots(resolved: Path, allowed_roots: Iterable[str]) -> bool:
    """Check if resolved is within any allowlist root."""
    try:
        for root in allowed_roots:
            r = Path(root).expanduser().resolve()
            # check: resolved == root OR root is an ancestor of resolved
            if r == resolved or r in resolved.parents:
                return True
        return False
    except Exception:
        return False


def list_directory(path: str, depth: int = 1, max_entries: int = 100) -> List[Dict]:
    """Synchronous directory listing helper for small responses (metadata only)."""
    resolved = canonicalize_path(path)
    if not is_under_allowed_roots(resolved, settings.ALLOWED_PATHS):
        raise PermissionError("path not under allowed roots")
    results: List[Dict] = []

    def walk(curr: Path, d: int):
        nonlocal results
        if d < 0 or len(results) >= max_entries:
            return
        try:
            for child in curr.iterdir():
                try:
                    st = child.stat()
                    results.append(
                        {
                            "name": child.name,
                            "path": str(child),
                            "is_dir": child.is_dir(),
                            "size": st.st_size,
                            "mtime": int(st.st_mtime),
                        }
                    )
                except Exception:
                    # ignore unreadable entries
                    continue
                if child.is_dir():
                    walk(child, d - 1)
                if len(results) >= max_entries:
                    return
        except Exception:
            return

    walk(resolved, depth)
    return results


def get_top_n_by_size(
    root: str,
    n: int = 10,
    max_depth: int = 3,
    allowed_roots: Optional[Iterable[str]] = None,
) -> List[Dict]:
    """Return top-n largest files and directories (by aggregated size).
    This function avoids reading file contents and uses os.stat to compute sizes.
    Directory size is the sum of contained files (walked up to max_depth).
    Memory-efficient: yields results after computing sizes; does not load files.
    """
    resolved = canonicalize_path(root)
    roots = list(allowed_roots) if allowed_roots is not None else settings.ALLOWED_PATHS
    if not is_under_allowed_roots(resolved, roots):
        raise PermissionError("path not under allowed roots")

    size_map: Dict[str, int] = {}
    # breadth-first walk limited by depth
    queue: List[Tuple[Path, int]] = [(resolved, 0)]
    while queue:
        curr, depth = queue.pop(0)
        if depth > max_depth:
            continue
        total = 0
        try:
            for entry in curr.iterdir():
                try:
                    if entry.is_file():
                        try:
                            total += entry.stat().st_size
                        except Exception:
                            continue
                    elif entry.is_dir():
                        queue.append((entry, depth + 1))
                except Exception:
                    continue
        except Exception:
            continue
        size_map[str(curr)] = total

    # include files at root too (flat files)
    try:
        for f in resolved.rglob("*"):
            try:
                if f.is_file():
                    size_map[str(f)] = f.stat().st_size
            except Exception:
                continue
    except Exception:
        pass

    # convert map to sorted list
    items = sorted(size_map.items(), key=lambda kv: kv[1], reverse=True)
    result: List[Dict] = []
    for path_str, sz in items[:n]:
        result.append({"path": path_str, "size": sz})
    return result


async def stream_file(
    path: str,
    offset: int = 0,
    length: Optional[int] = None,
    chunk_size: Optional[int] = None,
) -> AsyncIterator[bytes]:
    """Async generator to stream file content safely, honoring limits."""
    resolved = canonicalize_path(path)
    if not is_under_allowed_roots(resolved, settings.ALLOWED_PATHS):
        raise PermissionError("path not under allowed roots")

    # determine max allowed bytes
    max_allowed = settings.MAX_BYTES_PER_FILE
    # If token provides larger allowance, that is enforced higher up (token layer)
    if resolved.is_dir():
        raise IsADirectoryError(str(resolved))
    size = resolved.stat().st_size
    if length is None:
        to_read = min(size - offset, max_allowed)
    else:
        to_read = min(length, max_allowed, max(0, size - offset))

    if to_read <= 0:
        return

    chunk_size = chunk_size or settings.CHUNK_SIZE
    async with aiofiles.open(resolved, "rb") as f:
        # aiofiles' file object supports seek/read asynchronously
        await f.seek(offset)
        remaining = to_read
        while remaining > 0:
            read_bytes = await f.read(min(chunk_size, remaining))
            if not read_bytes:
                break
            remaining -= len(read_bytes)
            yield read_bytes
