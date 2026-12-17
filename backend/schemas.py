"""Reject malformed input before retrieval. Never store rejected request bodies."""

import re
from datetime import date, datetime, timezone
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

Label = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class Payload(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, strict=True)


class Question(Payload):
    question: str = Field(min_length=3, max_length=500)

    @field_validator("question")
    @classmethod
    def synthetic_only(cls, value):
        if (len(re.findall(r"\d", value)) >= 6 or "@" in value
                or re.search(r"(?i)(?:pin|şifre[m]?|parola[m]?|cvv|otp)\s*[:=]?\s*\d", value)):
            raise ValueError("Sensitive input")
        return value


class Rating(Payload):
    rating: int = Field(ge=-1, le=1)

    @field_validator("rating")
    @classmethod
    def nonzero(cls, value):
        if not value:
            raise ValueError("Zero rating")
        return value


class Procedure(Payload):
    document_id: str = Field(pattern=r"^NB-[0-9]{3}$")
    title: Label
    section: Label
    category: Label
    version: int = Field(ge=1, le=999999)
    access_level: Literal["internal", "operations"]
    effective_date: date = Field(strict=False)
    keywords: list[Label] = Field(min_length=1, max_length=24)
    text: str = Field(min_length=10, max_length=1500)

    @field_validator("effective_date")
    @classmethod
    def effective(cls, value):
        if value > datetime.now(timezone.utc).date():
            raise ValueError("Future editions cannot be activated")
        return value


class Citation(BaseModel):
    document_id: str
    title: str
    section: str
    version: int
    text: str


class Answer(BaseModel):
    interaction_id: str
    status: Literal["answered", "clarify", "unanswered", "out_of_scope"]
    answer: str
    sources: list[Citation]
    response_ms: float
    generation_ms: float | None
    mode: str
