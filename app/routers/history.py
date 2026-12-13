from typing import Annotated

from fastapi import APIRouter, Depends

from app.controllers.authentication import current_user
from app.controllers.history import ScheduledRunController
from app.handlers.crawler_records import Document
from app.routers.monitoring_configuration import Limit, Offset, Records
from app.runtime import ApiRuntime, get_runtime
from app.schemas import DocumentPage

router = APIRouter(dependencies=[Depends(current_user)], tags=["Scheduled runs"])
Runtime = Annotated[ApiRuntime, Depends(get_runtime)]


@router.get("/runs", response_model=DocumentPage)
def list_runs(
    records: Records, runtime: Runtime, limit: Limit = 50, offset: Offset = 0
) -> DocumentPage:
    return ScheduledRunController(records, runtime.settings.tenant_id).list_runs(
        limit, offset
    )


@router.get("/runs/latest", response_model=Document)
def latest_completed_run(records: Records, runtime: Runtime) -> Document:
    return ScheduledRunController(
        records, runtime.settings.tenant_id
    ).latest_completed_run()


@router.get("/runs/{run_id}", response_model=Document)
def get_run(run_id: str, records: Records, runtime: Runtime) -> Document:
    return ScheduledRunController(records, runtime.settings.tenant_id).get_run(run_id)
