from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from azure.core.exceptions import AzureError
from azure.cosmos.exceptions import CosmosHttpResponseError
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from app.config import get_settings
from app.handlers.platform_database import Database
from app.routers import router
from app.runtime import ApiRuntime

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    logger.info("Starting BIS Platform API")
    settings = get_settings()
    database = Database(settings.database_path)
    database.initialize()
    app.state.runtime = ApiRuntime(settings, database)
    logger.info("BIS Platform API ready; account database initialized")
    try:
        yield
    finally:
        logger.info("BIS Platform API stopped")


app = FastAPI(
    title="BIS Platform API",
    version="0.1.0",
    description="Source and topic CRUD, crawler results, authentication, and run history for the BIS platform UI.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(get_settings().cors_origins),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.exception_handler(AzureError)
async def cosmos_error_response(request: Request, error: AzureError) -> JSONResponse:
    status_code = 503
    detail = "Crawler storage is temporarily unavailable"
    if isinstance(error, CosmosHttpResponseError):
        if error.status_code == 409:
            status_code, detail = 409, "A record with this ID already exists"
        elif error.status_code == 412:
            status_code, detail = 409, "Record changed concurrently; reload and retry"
    logger.error(
        "Cosmos request failed: {} {} -> {} ({})",
        request.method,
        request.url.path,
        status_code,
        type(error).__name__,
    )
    return JSONResponse(status_code=status_code, content={"detail": detail})
