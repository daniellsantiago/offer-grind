from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from offer_grind.models.experience import Experience
from offer_grind.models.story import Story, StoryRevision
from offer_grind.schemas.story import (
    StoryCreate,
    StoryMetric,
    StoryResponse,
    StoryStatus,
    StorySummary,
    StoryUpdate,
    validate_ready_story,
)


class StoryService:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def create_story(self, data: StoryCreate) -> StoryResponse:
        with self._session_factory() as session:
            if session.get(Experience, data.experience_id) is None:
                raise ValueError(f"Experience {data.experience_id} not found.")

            story = Story(
                experience_id=data.experience_id,
                title=data.title,
                situation=data.situation,
                task=data.task,
                action=data.action,
                result=data.result,
                metrics=[metric.model_dump() for metric in data.metrics],
                no_metrics=data.no_metrics,
                raw_notes=data.raw_notes,
                status=data.status,
            )
            session.add(story)
            session.commit()
            session.refresh(story)
            return StoryResponse.model_validate(story)

    def list_stories(
        self,
        experience_id: int | None = None,
        status: StoryStatus | None = None,
    ) -> list[StorySummary]:
        with self._session_factory() as session:
            stmt = select(Story)
            if experience_id is not None:
                stmt = stmt.where(Story.experience_id == experience_id)
            if status is not None:
                stmt = stmt.where(Story.status == status)
            stmt = stmt.order_by(Story.updated_at.desc(), Story.id.desc())
            stories = session.scalars(stmt).all()
            return [StorySummary.model_validate(story) for story in stories]

    def get_story(
        self,
        story_id: int,
        include_raw_notes: bool = False,
    ) -> StoryResponse:
        with self._session_factory() as session:
            story = session.get(Story, story_id)
            if story is None:
                raise ValueError(f"Story {story_id} not found.")
            response = StoryResponse.model_validate(story)
            if not include_raw_notes:
                return response.model_copy(update={"raw_notes": None})
            return response

    def update_story(self, story_id: int, data: StoryUpdate) -> StoryResponse:
        with self._session_factory() as session:
            story = session.get(Story, story_id)
            if story is None:
                raise ValueError(f"Story {story_id} not found.")

            updates = data.model_dump(exclude_unset=True)
            if not updates:
                return StoryResponse.model_validate(story)

            next_status = updates.get("status", story.status)
            if next_status == "ready":
                raw_metrics = updates.get("metrics", story.metrics)
                parsed_metrics = [
                    StoryMetric.model_validate(metric) for metric in raw_metrics
                ]
                validate_ready_story(
                    situation=updates.get("situation", story.situation),
                    task=updates.get("task", story.task),
                    action=updates.get("action", story.action),
                    result=updates.get("result", story.result),
                    metrics=parsed_metrics,
                    no_metrics=updates.get("no_metrics", story.no_metrics),
                )

            snapshot = StoryResponse.model_validate(story).model_dump(mode="json")
            session.add(StoryRevision(story_id=story.id, snapshot=snapshot))

            for field, value in updates.items():
                setattr(story, field, value)

            session.commit()
            session.refresh(story)
            return StoryResponse.model_validate(story)
