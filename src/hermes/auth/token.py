# src/hermes/auth/token.py
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
import os
from pathlib import Path
import jwt  # PyJWT
from pydantic import BaseModel
from ..config.settings import settings
import secrets

SECRET_PATH = Path(os.path.expanduser("~")) / ".hermes" / "secret"
SECRET_PATH.parent.mkdir(parents=True, exist_ok=True)
# ensure file has restrictive permissions - best-effort (Windows behaves differently)
if not SECRET_PATH.exists():
    # create a strong random secret (32 bytes)
    token = secrets.token_hex(32)
    SECRET_PATH.write_text(token)
    try:
        # POSIX only - set to 0o600
        SECRET_PATH.chmod(0o600)
    except Exception:
        pass

_SECRET = SECRET_PATH.read_text().strip()


class TokenClaims(BaseModel):
    sub: str
    iat: int
    exp: int
    allowed_paths: List[str]
    ops: List[str]  # allowed operations: "list","read","search"
    max_bytes_per_file: Optional[int] = None


def issue_token(
    sub: str,
    allowed_paths: List[str],
    ops: List[str],
    ttl_seconds: Optional[int] = None,
    max_bytes_per_file: Optional[int] = None,
) -> str:
    ttl = ttl_seconds or settings.TOKEN_TTL_SECONDS
    iat = datetime.utcnow()
    exp = iat + timedelta(seconds=ttl)
    payload: Dict[str, Any] = {
        "sub": sub,
        "iat": int(iat.timestamp()),
        "exp": int(exp.timestamp()),
        "allowed_paths": allowed_paths,
        "ops": ops,
    }
    if max_bytes_per_file:
        payload["max_bytes_per_file"] = int(max_bytes_per_file)
    token = jwt.encode(payload, _SECRET, algorithm="HS256")
    return token


def decode_and_verify(token: str) -> TokenClaims:
    try:
        data = jwt.decode(
            token,
            _SECRET,
            algorithms=["HS256"],
            options={"require": ["exp", "iat", "sub"]},
        )
        claims = TokenClaims(**data)
        return claims
    except jwt.ExpiredSignatureError as exc:
        raise ValueError("token expired") from exc
    except jwt.InvalidTokenError as exc:
        raise ValueError("invalid token") from exc


# minimal CLI utility (callable)
def cli_issue_sample():
    import uuid

    t = issue_token(
        sub=str(uuid.uuid4()),
        allowed_paths=settings.ALLOWED_PATHS,
        ops=["list", "read", "search"],
    )
    print(t)


if __name__ == "__main__":
    cli_issue_sample()
