from datetime import datetime
from typing import Literal, Self
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

StoryStatus = Literal["draft", "ready", "archived"]
MetricSource = Literal["measured", "estimated"]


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


def validate_ready_story(
    *,
    situation: str,
    task: str,
    action: str,
    result: str,
    metrics: list[StoryMetric],
    no_metrics: bool,
) -> None:
    missing: list[str] = []
    for name, value in (
        ("situation", situation),
        ("task", task),
        ("action", action),
        ("result", result),
    ):
        if not value.strip():
            missing.append(name)

    if not metrics and not no_metrics:
        missing.append("metrics (or set no_metrics=true)")

    if missing:
        raise ValueError(f"Story can't be ready: missing {', '.join(missing)}")


class StoryCreate(BaseModel):
    experience_id: UUID
    title: str
    situation: str = ""
    task: str = ""
    action: str = ""
    result: str = ""
    metrics: list[StoryMetric] = Field(default_factory=list)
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

    @model_validator(mode="after")
    def validate_ready_requirements(self) -> Self:
        if self.status == "ready":
            validate_ready_story(
                situation=self.situation,
                task=self.task,
                action=self.action,
                result=self.result,
                metrics=self.metrics,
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
    no_metrics: bool
    raw_notes: str | None = None
    status: StoryStatus
    created_at: datetime
    updated_at: datetime
