from __future__ import annotations

from datetime import date
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    HttpUrl,
    JsonValue,
    StringConstraints,
    field_validator,
    model_validator,
)


class SignupRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=1, max_length=120)
    password: str = Field(min_length=12, max_length=256)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=256)


class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    created_at: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 86400
    user: UserResponse


NonBlankText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)
]
RecordIdentifier = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=255, pattern=r"^[^/\\?#]+$"
    ),
]


class SourceCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: RecordIdentifier
    name: NonBlankText
    url: HttpUrl
    status: Literal["active", "disabled"] = "active"
    jurisdictions: list[NonBlankText] = Field(max_length=100)
    languages: list[NonBlankText] = Field(max_length=100)


class SourceUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: NonBlankText | None = None
    url: HttpUrl | None = None
    status: Literal["active", "disabled"] | None = None
    jurisdictions: list[NonBlankText] | None = Field(default=None, max_length=100)
    languages: list[NonBlankText] | None = Field(default=None, max_length=100)

    @model_validator(mode="after")
    def validate_changes(self) -> SourceUpdate:
        if not self.model_fields_set or any(
            getattr(self, field) is None for field in self.model_fields_set
        ):
            raise ValueError("Provide at least one field; fields cannot be null")
        return self


class SourceResponse(SourceCreate):
    model_config = ConfigDict(extra="ignore")
    date_added: date


class TopicCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    topic: NonBlankText

    @field_validator("topic")
    @classmethod
    def normalize_topic(cls, value: str) -> str:
        return " ".join(value.split())


class TopicUpdate(TopicCreate):
    pass


class TopicResponse(TopicCreate):
    model_config = ConfigDict(extra="ignore")
    id: str
    client_id: str


class DocumentPage(BaseModel):
    items: list[dict[str, JsonValue]]
    total: int
    limit: int
    offset: int


class SourcePage(BaseModel):
    items: list[SourceResponse]
    total: int
    limit: int
    offset: int


class TopicPage(BaseModel):
    items: list[TopicResponse]
    total: int
    limit: int
    offset: int
