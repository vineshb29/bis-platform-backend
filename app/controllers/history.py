from fastapi import HTTPException

from app.controllers.crawler_results import CrawlerResultController, tenant_collection
from app.controllers.monitoring_configuration import public_document
from app.handlers.crawler_records import CrawlerRecordHandler, Document
from app.schemas import DocumentPage


class ScheduledRunController:
    def __init__(self, records: CrawlerRecordHandler, tenant_id: str | None) -> None:
        self.collection = tenant_collection("bis_pipeline_runs", tenant_id)
        self.records = records

    def list_runs(self, limit: int, offset: int) -> DocumentPage:
        return CrawlerResultController(self.records, self.collection).list_results(
            limit,
            offset,
            order_by="startedAt",
            descending=True,
        )

    def get_run(self, run_id: str) -> Document:
        return CrawlerResultController(self.records, self.collection).get_result(run_id)

    def latest_completed_run(self) -> Document:
        document = self.records.latest_completed_run(self.collection.scope_value or "")
        if document is None:
            raise HTTPException(404, "No completed crawler run is available")
        return public_document(document)
