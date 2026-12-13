from typing import Annotated

from fastapi import APIRouter, Depends

from app.controllers.authentication import current_user
from app.controllers.crawler_results import CrawlerResultController, tenant_collection
from app.controllers.monitoring_configuration import CLIENTS
from app.handlers.crawler_records import Document
from app.routers.monitoring_configuration import Limit, Offset, Records
from app.runtime import ApiRuntime, get_runtime
from app.schemas import DocumentPage

router = APIRouter(dependencies=[Depends(current_user)], tags=["Crawler results"])
Runtime = Annotated[ApiRuntime, Depends(get_runtime)]


@router.get("/clients", response_model=DocumentPage)
def list_clients(
    records: Records, limit: Limit = 50, offset: Offset = 0
) -> DocumentPage:
    return CrawlerResultController(records, CLIENTS).list_results(limit, offset)


@router.get("/clients/{client_id}", response_model=Document)
def get_client(client_id: str, records: Records) -> Document:
    return CrawlerResultController(records, CLIENTS).get_result(client_id)


@router.get("/episodes", response_model=DocumentPage)
def list_episodes(
    records: Records, runtime: Runtime, limit: Limit = 50, offset: Offset = 0
) -> DocumentPage:
    collection = tenant_collection(
        "bis_world_event_episodes", runtime.settings.tenant_id
    )
    return CrawlerResultController(records, collection).list_results(
        limit, offset, order_by="lastUpdatedAt", descending=True
    )


@router.get("/episodes/{episode_id}", response_model=Document)
def get_episode(episode_id: str, records: Records, runtime: Runtime) -> Document:
    collection = tenant_collection(
        "bis_world_event_episodes", runtime.settings.tenant_id
    )
    return CrawlerResultController(records, collection).get_result(episode_id)
