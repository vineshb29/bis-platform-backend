from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response

from app.controllers.authentication import current_user
from app.controllers.monitoring_configuration import (
    SourceController,
    TopicController,
)
from app.handlers.crawler_records import (
    CrawlerRecordHandler,
    Document,
    get_crawler_records,
)
from app.schemas import (
    SourceCreate,
    SourcePage,
    SourceResponse,
    SourceUpdate,
    TopicCreate,
    TopicPage,
    TopicResponse,
    TopicUpdate,
)

router = APIRouter(
    dependencies=[Depends(current_user)], tags=["Monitoring configuration"]
)
Records = Annotated[CrawlerRecordHandler, Depends(get_crawler_records)]
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0, le=100000)]


@router.get("/sources", response_model=SourcePage)
def list_sources(records: Records, limit: Limit = 50, offset: Offset = 0) -> SourcePage:
    return SourceController(records).list_sources(limit, offset)


@router.post("/sources", response_model=SourceResponse, status_code=201)
def create_source(body: SourceCreate, records: Records) -> Document:
    return SourceController(records).create_source(body)


@router.get("/sources/{source_id}", response_model=SourceResponse)
def get_source(source_id: str, records: Records) -> Document:
    return SourceController(records).get_source(source_id)


@router.patch("/sources/{source_id}", response_model=SourceResponse)
def update_source(source_id: str, body: SourceUpdate, records: Records) -> Document:
    return SourceController(records).update_source(source_id, body)


@router.delete("/sources/{source_id}", status_code=204)
def delete_source(source_id: str, records: Records) -> Response:
    SourceController(records).delete_source(source_id)
    return Response(status_code=204)


@router.get("/clients/{client_id}/topics", response_model=TopicPage)
def list_topics(
    client_id: str, records: Records, limit: Limit = 50, offset: Offset = 0
) -> TopicPage:
    return TopicController(records, client_id).list_topics(limit, offset)


@router.post(
    "/clients/{client_id}/topics", response_model=TopicResponse, status_code=201
)
def create_topic(client_id: str, body: TopicCreate, records: Records) -> Document:
    return TopicController(records, client_id).create_topic(body)


@router.get("/clients/{client_id}/topics/{topic_id}", response_model=TopicResponse)
def get_topic(client_id: str, topic_id: str, records: Records) -> Document:
    return TopicController(records, client_id).get_topic(topic_id)


@router.patch("/clients/{client_id}/topics/{topic_id}", response_model=TopicResponse)
def update_topic(
    client_id: str, topic_id: str, body: TopicUpdate, records: Records
) -> Document:
    return TopicController(records, client_id).update_topic(topic_id, body)


@router.delete("/clients/{client_id}/topics/{topic_id}", status_code=204)
def delete_topic(client_id: str, topic_id: str, records: Records) -> Response:
    TopicController(records, client_id).delete_topic(topic_id)
    return Response(status_code=204)
