from datetime import date, datetime
from typing import Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from offer_grind.schemas.experience import ExperienceResponse
from offer_grind.schemas.story import StoryBulletPoint, StoryMetric, StoryStatus


def _require_non_empty(value: str) -> str:
    stripped = value.strip()
    if not stripped:
        raise ValueError("Field must not be empty.")
    return stripped


def _optional_trimmed(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def _validate_http_url(value: str) -> str:
    stripped = _require_non_empty(value)
    if not stripped.startswith(("http://", "https://")):
        raise ValueError("URL must start with http:// or https://.")
    return stripped


class ProfileLink(BaseModel):
    label: str
    url: str

    @field_validator("label")
    @classmethod
    def validate_label(cls, value: str) -> str:
        return _require_non_empty(value)

    @field_validator("url")
    @classmethod
    def validate_url(cls, value: str) -> str:
        return _validate_http_url(value)


class SkillGroup(BaseModel):
    category: str
    items: list[str]

    @field_validator("category")
    @classmethod
    def validate_category(cls, value: str) -> str:
        return _require_non_empty(value)

    @field_validator("items")
    @classmethod
    def validate_items(cls, value: list[str]) -> list[str]:
        cleaned = [item.strip() for item in value if item.strip()]
        if not cleaned:
            raise ValueError("Skill group must contain at least one item.")
        return cleaned


class EducationEntry(BaseModel):
    degree: str
    institution: str
    url: str | None = None
    start_date: date | None = None
    end_date: date | None = None

    @field_validator("degree", "institution")
    @classmethod
    def validate_required_text(cls, value: str) -> str:
        return _require_non_empty(value)

    @field_validator("url")
    @classmethod
    def validate_optional_url(cls, value: str | None) -> str | None:
        cleaned = _optional_trimmed(value)
        if cleaned is None:
            return None
        return _validate_http_url(cleaned)

    @model_validator(mode="after")
    def validate_date_range(self) -> Self:
        if (
            self.start_date is not None
            and self.end_date is not None
            and self.end_date < self.start_date
        ):
            raise ValueError("end_date must be on or after start_date.")
        return self


class LanguageProficiency(BaseModel):
    language: str
    proficiency: str

    @field_validator("language", "proficiency")
    @classmethod
    def validate_required_text(cls, value: str) -> str:
        return _require_non_empty(value)


class CVProfileUpsert(BaseModel):
    full_name: str
    email: str
    phone: str | None = None
    location: str | None = None
    links: list[ProfileLink] = Field(default_factory=list)
    skills_summary: str | None = None
    skill_groups: list[SkillGroup] = Field(default_factory=list)
    education: list[EducationEntry] = Field(default_factory=list)
    languages: list[LanguageProficiency] = Field(default_factory=list)

    @field_validator("full_name", "email")
    @classmethod
    def validate_required_text(cls, value: str) -> str:
        return _require_non_empty(value)

    @field_validator("phone", "location", "skills_summary")
    @classmethod
    def validate_optional_text(cls, value: str | None) -> str | None:
        return _optional_trimmed(value)


class CVProfileResponse(CVProfileUpsert):
    model_config = ConfigDict(from_attributes=True)

    updated_at: datetime


class StoryDetail(BaseModel):
    id: UUID
    title: str
    situation: str
    task: str
    action: str
    result: str
    metrics: list[StoryMetric]
    bullet_points: list[StoryBulletPoint]
    no_metrics: bool
    raw_notes: str | None = None
    status: StoryStatus
    updated_at: datetime
    missing_fields: list[str]


class ExperienceWithStories(ExperienceResponse):
    stories: list[StoryDetail] = Field(default_factory=list)


class ProfileSnapshot(BaseModel):
    cv_profile: CVProfileResponse | None = None
    experiences: list[ExperienceWithStories]
