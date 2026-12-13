from fastapi import APIRouter

from app.routers import (
    authentication,
    crawler_results,
    history,
    monitoring_configuration,
)

router = APIRouter(prefix="/api/v1")
for module in (
    authentication,
    history,
    monitoring_configuration,
    crawler_results,
):
    router.include_router(module.router)
