from collections.abc import Iterator
from dataclasses import dataclass
from typing import Literal

from azure.core import MatchConditions
from azure.cosmos import CosmosClient, DatabaseProxy
from azure.cosmos.exceptions import CosmosResourceNotFoundError
from fastapi import HTTPException
from loguru import logger
from pydantic import JsonValue

from app.config.cosmos import CosmosSettings

type Document = dict[str, JsonValue]


@dataclass(frozen=True, slots=True)
class CrawlerCollection:
    container: str
    scope_field: str | None = None
    scope_value: str | None = None


class CrawlerRecordHandler:
    """Access existing crawler collections without provisioning or duplicating them."""

    def __init__(self, database: DatabaseProxy) -> None:
        self.database = database

    def list_records(
        self,
        collection: CrawlerCollection,
        limit: int,
        offset: int,
        *,
        order_by: Literal["id", "startedAt", "lastUpdatedAt"] = "id",
        descending: bool = False,
    ) -> tuple[list[Document], int]:
        logger.debug(
            "Listing {} records: limit={}, offset={}",
            collection.container,
            limit,
            offset,
        )
        container = self.database.get_container_client(collection.container)
        predicate, parameters = self._scope(collection)
        direction = "DESC" if descending else "ASC"
        rows = list(
            container.query_items(
                query=f"SELECT * FROM c WHERE {predicate} ORDER BY c.{order_by} {direction} OFFSET @offset LIMIT @limit",
                parameters=[
                    *parameters,
                    {"name": "@offset", "value": offset},
                    {"name": "@limit", "value": limit},
                ],
                enable_cross_partition_query=True,
            )
        )
        counts = list(
            container.query_items(
                query=f"SELECT VALUE COUNT(1) FROM c WHERE {predicate}",
                parameters=parameters,
                enable_cross_partition_query=True,
            )
        )
        logger.debug(
            "Read {} of {} records from {}", len(rows), counts[0], collection.container
        )
        return rows, int(counts[0])

    def latest_completed_run(self, tenant_id: str) -> Document | None:
        logger.debug("Reading latest completed crawler run")
        rows = list(
            self.database.get_container_client("bis_pipeline_runs").query_items(
                query=(
                    "SELECT TOP 1 * FROM c WHERE c.tenantId = @tenant "
                    "AND c.status = @status AND IS_STRING(c.completedAt) "
                    "ORDER BY c.completedAt DESC"
                ),
                parameters=[
                    {"name": "@tenant", "value": tenant_id},
                    {"name": "@status", "value": "completed"},
                ],
                enable_cross_partition_query=True,
            )
        )
        logger.debug(
            "Latest completed crawler run {}", "found" if rows else "not available"
        )
        return rows[0] if rows else None

    def get_record(self, collection: CrawlerCollection, identifier: str) -> Document:
        logger.debug("Reading record {} from {}", identifier, collection.container)
        predicate, parameters = self._scope(collection)
        rows = list(
            self.database.get_container_client(collection.container).query_items(
                query=f"SELECT TOP 2 * FROM c WHERE {predicate} AND c.id = @id",
                parameters=[*parameters, {"name": "@id", "value": identifier}],
                enable_cross_partition_query=True,
            )
        )
        if not rows:
            logger.debug("Record {} not found in {}", identifier, collection.container)
            raise HTTPException(404, "Record not found")
        if len(rows) > 1:
            logger.warning(
                "Ambiguous record {} in {}", identifier, collection.container
            )
            raise HTTPException(409, "Record ID is ambiguous across partitions")
        return rows[0]

    def create_record(
        self, collection: CrawlerCollection, document: Document
    ) -> Document:
        created = self.database.get_container_client(collection.container).create_item(
            document
        )
        logger.info("Created record {} in {}", created["id"], collection.container)
        return created

    def replace_record(
        self, collection: CrawlerCollection, previous: Document, document: Document
    ) -> Document:
        container = self.database.get_container_client(collection.container)
        if self._partition_key(collection, previous) != self._partition_key(
            collection, document
        ):
            raise HTTPException(409, "The container partition key cannot be changed")
        updated = container.replace_item(
            item=str(previous["id"]),
            body=document,
            etag=str(previous["_etag"]),
            match_condition=MatchConditions.IfNotModified,
        )
        logger.info("Updated record {} in {}", updated["id"], collection.container)
        return updated

    def delete_record(self, collection: CrawlerCollection, document: Document) -> None:
        self.database.get_container_client(collection.container).delete_item(
            item=str(document["id"]),
            partition_key=self._partition_key(collection, document),
            etag=str(document["_etag"]),
            match_condition=MatchConditions.IfNotModified,
        )
        logger.info("Deleted record {} from {}", document["id"], collection.container)

    def _partition_key(
        self, collection: CrawlerCollection, document: Document
    ) -> JsonValue:
        metadata = self.database.get_container_client(collection.container).read()
        paths = metadata["partitionKey"]["paths"]
        if len(paths) != 1 or paths[0].count("/") != 1:
            raise HTTPException(503, "Unsupported crawler container partition layout")
        field = paths[0][1:]
        if field not in document:
            raise HTTPException(503, "Crawler record is missing its partition key")
        return document[field]

    @staticmethod
    def _scope(collection: CrawlerCollection) -> tuple[str, list[dict[str, str]]]:
        if collection.scope_field:
            return f"c.{collection.scope_field} = @scope", [
                {"name": "@scope", "value": collection.scope_value or ""}
            ]
        return "true", []


def get_crawler_records() -> Iterator[CrawlerRecordHandler]:
    try:
        settings = CosmosSettings.from_environment()
    except ValueError as error:
        logger.error("Crawler Cosmos storage is not configured")
        raise HTTPException(503, "Crawler Cosmos storage is not configured") from error
    try:
        if settings.endpoint and settings.key:
            client = CosmosClient(settings.endpoint, credential=settings.key)
        else:
            client = CosmosClient.from_connection_string(
                settings.connection_string or ""
            )
    except ValueError as error:
        logger.error("Crawler Cosmos storage configuration is invalid")
        raise HTTPException(
            503, "Crawler Cosmos storage configuration is invalid"
        ) from error
    with client:
        try:
            yield CrawlerRecordHandler(
                client.get_database_client(settings.database_name)
            )
        except CosmosResourceNotFoundError as error:
            logger.warning(
                "Crawler container is missing or a record was removed concurrently"
            )
            raise HTTPException(
                503,
                "Crawler container is missing or the record was removed concurrently",
            ) from error
