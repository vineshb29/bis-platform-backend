import hashlib
from datetime import UTC, datetime

from app.handlers.crawler_records import (
    CrawlerCollection,
    CrawlerRecordHandler,
    Document,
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

SOURCES = CrawlerCollection("bis_sources")
CLIENTS = CrawlerCollection("bis_clients")


def public_document(document: Document) -> Document:
    return {key: value for key, value in document.items() if not key.startswith("_")}


class SourceController:
    def __init__(self, records: CrawlerRecordHandler) -> None:
        self.records = records

    def list_sources(self, limit: int, offset: int) -> SourcePage:
        items, total = self.records.list_records(SOURCES, limit, offset)
        return SourcePage(
            items=[SourceResponse.model_validate(item) for item in items],
            total=total,
            limit=limit,
            offset=offset,
        )

    def get_source(self, identifier: str) -> Document:
        return public_document(self.records.get_record(SOURCES, identifier))

    def create_source(self, body: SourceCreate) -> Document:
        document = body.model_dump(mode="json")
        document["date_added"] = datetime.now(UTC).date().isoformat()
        return public_document(self.records.create_record(SOURCES, document))

    def update_source(self, identifier: str, body: SourceUpdate) -> Document:
        previous = self.records.get_record(SOURCES, identifier)
        document = public_document(previous)
        document.update(body.model_dump(mode="json", exclude_unset=True))
        return public_document(self.records.replace_record(SOURCES, previous, document))

    def delete_source(self, identifier: str) -> None:
        self.records.delete_record(
            SOURCES, self.records.get_record(SOURCES, identifier)
        )


class TopicController:
    def __init__(self, records: CrawlerRecordHandler, client_id: str) -> None:
        self.records = records
        self.client_id = client_id
        self.collection = CrawlerCollection("bis_client_topics", "client_id", client_id)

    def list_topics(self, limit: int, offset: int) -> TopicPage:
        self.records.get_record(CLIENTS, self.client_id)
        items, total = self.records.list_records(self.collection, limit, offset)
        return TopicPage(
            items=[TopicResponse.model_validate(item) for item in items],
            total=total,
            limit=limit,
            offset=offset,
        )

    def get_topic(self, identifier: str) -> Document:
        return public_document(self.records.get_record(self.collection, identifier))

    def create_topic(self, body: TopicCreate) -> Document:
        self.records.get_record(CLIENTS, self.client_id)
        # Match the crawler's topic identifier algorithm, including its literal separator.
        digest = hashlib.sha256(
            f"{self.client_id.casefold()}\\n{body.topic.casefold()}".encode()
        ).hexdigest()
        return public_document(
            self.records.create_record(
                self.collection,
                {
                    "id": f"topic_{digest[:24]}",
                    "client_id": self.client_id,
                    "topic": body.topic,
                },
            )
        )

    def update_topic(self, identifier: str, body: TopicUpdate) -> Document:
        previous = self.records.get_record(self.collection, identifier)
        document = public_document(previous)
        document["topic"] = body.topic
        return public_document(
            self.records.replace_record(self.collection, previous, document)
        )

    def delete_topic(self, identifier: str) -> None:
        self.records.delete_record(
            self.collection, self.records.get_record(self.collection, identifier)
        )
