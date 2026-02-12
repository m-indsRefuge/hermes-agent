# src/hermes/config/settings.py
from pathlib import Path
from typing import List
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Hermes-Agent"
    ENV: str = Field(default="development")
    HOST: str = Field(default="127.0.0.1")
    PORT: int = Field(default=8000)

    # default allowed path - override via .env
    ALLOWED_PATHS: List[str] = Field(default=[r"C:\SysLearn"])

    # token settings
    TOKEN_TTL_SECONDS: int = Field(default=300)  # 5 minutes
    # file read limits
    MAX_BYTES_PER_FILE: int = Field(default=1 * 1024 * 1024)  # 1 MiB
    PREVIEW_BYTES: int = Field(default=4096)  # snippet preview
    CHUNK_SIZE: int = Field(default=64 * 1024)  # 64 KiB
    GLOBAL_CONCURRENT_READS: int = Field(default=4)

    # Optional socket / named pipe path for Windows named pipe or Unix UDS
    SOCKET_PATH: str = Field(default=r"\\.\pipe\hermes-agent")

    LOG_LEVEL: str = Field(default="INFO")

    # --- Validators ---
    @field_validator("ALLOWED_PATHS", mode="before")
    def split_paths(cls, v):
        """Allow comma-separated string in env -> list of paths."""
        if isinstance(v, str):
            return [p.strip() for p in v.split(",") if p.strip()]
        return v

    # --- Config ---
    model_config = {
        # Keep runtime behavior aligned with README instructions.
        "env_file": str(Path.cwd() / "config" / ".env"),
        "env_file_encoding": "utf-8",
        "extra": "ignore",  # ignore unexpected env vars
    }


# ✅ Explicit instantiation for Pydantic v2
settings = Settings.model_validate({})
