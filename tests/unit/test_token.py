# tests/unit/test_token.py
import pytest
from src.hermes.auth.token import issue_token, decode_and_verify
import time


def test_issue_and_decode():
    t = issue_token(
        sub="test-sub",
        allowed_paths=[r"C:\SysLearn"],
        ops=["list", "read"],
        ttl_seconds=2,
    )
    claims = decode_and_verify(t)
    assert claims.sub == "test-sub"
    assert "list" in claims.ops
    time.sleep(3)
    with pytest.raises(ValueError):
        decode_and_verify(t)
