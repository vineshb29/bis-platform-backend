from __future__ import annotations

from dataclasses import dataclass
from typing import cast

from fastapi import Request

from app.config import Settings
from app.handlers.platform_database import Database


@dataclass(frozen=True, slots=True)
class ApiRuntime:
    settings: Settings
    database: Database


def get_runtime(request: Request) -> ApiRuntime:
    return cast(ApiRuntime, request.app.state.runtime)
