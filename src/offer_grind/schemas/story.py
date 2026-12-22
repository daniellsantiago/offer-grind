from datetime import datetime
from typing import Literal, Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from offer_grind.domain.stories import validate_ready_story

StoryStatus = Literal["draft", "ready", "archived"]
MetricSource = Literal["measured", "estimated"]


def _require_non_empty_text(value: str) -> str:
    stripped = value.strip()
    if not stripped:
        raise ValueError("Field must not be empty.")
    return stripped


class StoryMetric(BaseModel):
    value: str
    description: str
    source: MetricSource

    @field_validator("value", "description")
    @classmethod
    def validate_non_empty_text(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Field must not be empty.")
        return stripped


class StoryBulletPoint(BaseModel):
    id: UUID
    label: str
    content: str

    @field_validator("label", "content")
    @classmethod
    def validate_non_empty_text(cls, value: str) -> str:
        return _require_non_empty_text(value)


class StoryBulletPointInput(BaseModel):
    id: UUID | None = None
    label: str
    content: str

    @field_validator("label", "content")
    @classmethod
    def validate_non_empty_text(cls, value: str) -> str:
        return _require_non_empty_text(value)


def _validate_unique_bullet_point_ids(
    bullet_points: list[StoryBulletPointInput],
) -> list[StoryBulletPointInput]:
    seen_ids: set[UUID] = set()
    for bullet_point in bullet_points:
        if bullet_point.id is None:
            continue
        if bullet_point.id in seen_ids:
            raise ValueError("bullet_points must not contain duplicate ids.")
        seen_ids.add(bullet_point.id)
    return bullet_points


class StoryCreate(BaseModel):
    experience_id: UUID
    title: str
    situation: str = ""
    task: str = ""
    action: str = ""
    result: str = ""
    metrics: list[StoryMetric] = Field(default_factory=list)
    bullet_points: list[StoryBulletPointInput] = Field(default_factory=list)
    no_metrics: bool = False
    raw_notes: str = ""
    status: StoryStatus = "draft"

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Title must not be empty.")
        return stripped

    @field_validator("bullet_points")
    @classmethod
    def validate_bullet_points(
        cls,
        value: list[StoryBulletPointInput],
    ) -> list[StoryBulletPointInput]:
        return _validate_unique_bullet_point_ids(value)

    @model_validator(mode="after")
    def validate_ready_requirements(self) -> Self:
        if self.status == "ready":
            validate_ready_story(
                situation=self.situation,
                task=self.task,
                action=self.action,
                result=self.result,
                has_metrics=bool(self.metrics),
                no_metrics=self.no_metrics,
            )
        return self


class StoryUpdate(BaseModel):
    title: str | None = None
    situation: str | None = None
    task: str | None = None
    action: str | None = None
    result: str | None = None
    metrics: list[StoryMetric] | None = None
    bullet_points: list[StoryBulletPointInput] | None = None
    no_metrics: bool | None = None
    raw_notes: str | None = None
    status: StoryStatus | None = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        if not stripped:
            raise ValueError("Title must not be empty.")
        return stripped

    @field_validator("bullet_points")
    @classmethod
    def validate_bullet_points(
        cls,
        value: list[StoryBulletPointInput] | None,
    ) -> list[StoryBulletPointInput] | None:
        if value is None:
            raise ValueError("bullet_points must be a list when provided.")
        return _validate_unique_bullet_point_ids(value)


class StorySummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    experience_id: UUID
    title: str
    status: StoryStatus
    updated_at: datetime


class StoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    experience_id: UUID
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
    created_at: datetime
    updated_at: datetime
