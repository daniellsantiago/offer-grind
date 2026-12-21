from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from offer_grind.schemas.experience import ExperienceResponse
from offer_grind.schemas.story import StoryMetric, StoryStatus


class StoryDetail(BaseModel):
    id: UUID
    title: str
    situation: str
    task: str
    action: str
    result: str
    metrics: list[StoryMetric]
    no_metrics: bool
    raw_notes: str | None = None
    status: StoryStatus
    updated_at: datetime
    missing_fields: list[str]


class ExperienceWithStories(ExperienceResponse):
    stories: list[StoryDetail] = Field(default_factory=list)


class ProfileSnapshot(BaseModel):
    experiences: list[ExperienceWithStories]
