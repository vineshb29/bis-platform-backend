import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CosmosSettings:
    database_name: str
    endpoint: str | None
    key: str | None
    connection_string: str | None

    @classmethod
    def from_environment(cls) -> "CosmosSettings":
        settings = cls(
            os.getenv("AZURE_COSMOS_DATABASE_NAME", ""),
            os.getenv("AZURE_COSMOS_ENDPOINT"),
            os.getenv("AZURE_COSMOS_KEY"),
            os.getenv("AZURE_COSMOS_CONNECTION_STRING"),
        )
        if not settings.database_name or bool(settings.endpoint) != bool(settings.key):
            raise ValueError("Incomplete Cosmos configuration")
        if not (settings.endpoint and settings.key) and not settings.connection_string:
            raise ValueError("Missing Cosmos credentials")
        return settings
