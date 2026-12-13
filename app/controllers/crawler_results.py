from typing import Literal

from fastapi import HTTPException

from app.controllers.monitoring_configuration import public_document
from app.handlers.crawler_records import (
    CrawlerCollection,
    CrawlerRecordHandler,
    Document,
)
from app.schemas import DocumentPage


class CrawlerResultController:
    def __init__(
        self, records: CrawlerRecordHandler, collection: CrawlerCollection
    ) -> None:
        self.records = records
        self.collection = collection

    def list_results(
        self,
        limit: int,
        offset: int,
        *,
        order_by: Literal["id", "startedAt", "lastUpdatedAt"] = "id",
        descending: bool = False,
    ) -> DocumentPage:
        items, total = self.records.list_records(
            self.collection, limit, offset, order_by=order_by, descending=descending
        )
        return DocumentPage(
            items=[public_document(item) for item in items],
            total=total,
            limit=limit,
            offset=offset,
        )

    def get_result(self, identifier: str) -> Document:
        return public_document(self.records.get_record(self.collection, identifier))


def tenant_collection(container: str, tenant_id: str | None) -> CrawlerCollection:
    if not tenant_id:
        raise HTTPException(503, "BIS_TENANT_ID is not configured")
    return CrawlerCollection(container, "tenantId", tenant_id)
