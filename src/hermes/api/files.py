# src/hermes/api/files.py
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional
from ..utils.safe_io import get_top_n_by_size
from ..auth.token import decode_and_verify, TokenClaims
from fastapi import Header
import asyncio

router = APIRouter(prefix="/fs", tags=["filesystem"])


def require_bearer_token(authorization: Optional[str] = Header(None)) -> TokenClaims:
    if not authorization:
        raise HTTPException(status_code=401, detail="missing authorization header")
    if not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="invalid authorization header")
    token = authorization.split(" ", 1)[1].strip()
    try:
        claims = decode_and_verify(token)
        return claims
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


@router.get("/scan")
async def scan_top(
    path: str,
    n: int = Query(10, ge=1, le=200),
    depth: int = Query(3, ge=1, le=8),
    claims: TokenClaims = Depends(require_bearer_token),
):
    # validate requested op
    if "list" not in claims.ops and "search" not in claims.ops:
        raise HTTPException(
            status_code=403, detail="token does not allow listing/search"
        )
    # ensure path is checked against token-scoped allowed roots
    # perform scan in threadpool to avoid blocking event loop
    loop = asyncio.get_event_loop()
    try:
        res = await loop.run_in_executor(
            None,
            lambda: get_top_n_by_size(
                root=path,
                n=n,
                max_depth=depth,
                allowed_roots=claims.allowed_paths,
            ),
        )
        return {"root": path, "results": res}
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except Exception:
        raise HTTPException(status_code=500, detail="scan failed")
