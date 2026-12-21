from datetime import date
from typing import Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from offer_grind.domain.experiences import validate_experience_date_range


class ExperienceCreate(BaseModel):
    company: str
    role: str
    start_date: date
    location: str | None = None
    end_date: date | None = None
    url: str | None = None
    stack: list[str] = Field(default_factory=list)

    @field_validator("company", "role")
    @classmethod
    def validate_non_empty_text(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Field must not be empty.")
        return stripped

    @model_validator(mode="after")
    def validate_date_range(self) -> Self:
        validate_experience_date_range(self.start_date, self.end_date)
        return self


class ExperienceUpdate(BaseModel):
    company: str | None = None
    role: str | None = None
    location: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    url: str | None = None
    stack: list[str] | None = None

    @field_validator("company", "role")
    @classmethod
    def validate_non_empty_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        if not stripped:
            raise ValueError("Field must not be empty.")
        return stripped


class ExperienceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company: str
    role: str
    location: str | None
    start_date: date
    end_date: date | None
    url: str | None
    stack: list[str]
