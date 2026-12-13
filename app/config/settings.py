from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Settings:
    database_path: Path
    tenant_id: str | None
    secret: str
    cors_origins: tuple[str, ...]


def get_settings() -> Settings:
    root = Path(__file__).resolve().parents[2]
    database_path = Path(
        os.getenv("BIS_PLATFORM_DATABASE", str(root / "data/platform.db"))
    )
    if not database_path.is_absolute():
        database_path = (root / database_path).resolve()
    origins = tuple(
        origin.strip()
        for origin in os.getenv(
            "BIS_PLATFORM_CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
        ).split(",")
        if origin.strip()
    )
    return Settings(
        database_path=database_path,
        tenant_id=os.getenv("BIS_TENANT_ID"),
        secret=os.getenv("BIS_PLATFORM_SECRET", "local-development-secret-change-me"),
        cors_origins=origins,
    )
