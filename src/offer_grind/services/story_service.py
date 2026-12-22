from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from offer_grind.database import open_tenant_session
from offer_grind.domain.stories import validate_ready_story
from offer_grind.models.experience import Experience
from offer_grind.models.story import Story, StoryRevision
from offer_grind.schemas.story import (
    StoryBulletPoint,
    StoryBulletPointInput,
    StoryCreate,
    StoryMetric,
    StoryResponse,
    StoryStatus,
    StorySummary,
    StoryUpdate,
)


class StoryService:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def create_story(self, user_id: UUID, data: StoryCreate) -> StoryResponse:
        with open_tenant_session(self._session_factory, user_id) as session:
            experience_stmt = select(Experience.id).where(
                Experience.id == data.experience_id,
                Experience.user_id == user_id,
            )
            if session.scalar(experience_stmt) is None:
                raise ValueError(f"Experience {data.experience_id} not found.")

            story = Story(
                user_id=user_id,
                experience_id=data.experience_id,
                title=data.title,
                situation=data.situation,
                task=data.task,
                action=data.action,
                result=data.result,
                metrics=[metric.model_dump() for metric in data.metrics],
                bullet_points=_serialize_bullet_points(data.bullet_points),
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
        user_id: UUID,
        experience_id: UUID | None = None,
        status: StoryStatus | None = None,
    ) -> list[StorySummary]:
        with open_tenant_session(self._session_factory, user_id) as session:
            stmt = select(Story).where(Story.user_id == user_id)
            if experience_id is not None:
                stmt = stmt.where(Story.experience_id == experience_id)
            if status is not None:
                stmt = stmt.where(Story.status == status)
            stmt = stmt.order_by(Story.updated_at.desc(), Story.id.desc())
            stories = session.scalars(stmt).all()
            return [StorySummary.model_validate(story) for story in stories]

    def get_story(
        self,
        user_id: UUID,
        story_id: UUID,
        include_raw_notes: bool = False,
    ) -> StoryResponse:
        with open_tenant_session(self._session_factory, user_id) as session:
            stmt = select(Story).where(
                Story.id == story_id,
                Story.user_id == user_id,
            )
            story = session.scalar(stmt)
            if story is None:
                raise ValueError(f"Story {story_id} not found.")
            response = StoryResponse.model_validate(story)
            if not include_raw_notes:
                return response.model_copy(update={"raw_notes": None})
            return response

    def update_story(
        self,
        user_id: UUID,
        story_id: UUID,
        data: StoryUpdate,
    ) -> StoryResponse:
        with open_tenant_session(self._session_factory, user_id) as session:
            stmt = select(Story).where(
                Story.id == story_id,
                Story.user_id == user_id,
            )
            story = session.scalar(stmt)
            if story is None:
                raise ValueError(f"Story {story_id} not found.")

            updates = data.model_dump(
                exclude_unset=True,
                exclude={"bullet_points"},
            )
            if (
                "bullet_points" in data.model_fields_set
                and data.bullet_points is not None
            ):
                updates["bullet_points"] = _serialize_bullet_points(data.bullet_points)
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
                    has_metrics=bool(parsed_metrics),
                    no_metrics=updates.get("no_metrics", story.no_metrics),
                )

            snapshot = StoryResponse.model_validate(story).model_dump(mode="json")
            session.add(
                StoryRevision(
                    user_id=user_id,
                    story_id=story.id,
                    snapshot=snapshot,
                )
            )

            for field, value in updates.items():
                setattr(story, field, value)

            session.commit()
            session.refresh(story)
            return StoryResponse.model_validate(story)


def _serialize_bullet_points(
    bullet_points: list[StoryBulletPointInput],
) -> list[dict[str, str]]:
    return [
        StoryBulletPoint(
            id=bullet_point.id or uuid4(),
            label=bullet_point.label,
            content=bullet_point.content,
        ).model_dump(mode="json")
        for bullet_point in bullet_points
    ]
