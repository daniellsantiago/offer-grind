from collections import defaultdict
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from offer_grind.database import open_tenant_session
from offer_grind.domain.stories import get_missing_ready_fields
from offer_grind.models.cv_profile import CVProfile
from offer_grind.models.experience import Experience
from offer_grind.models.story import Story
from offer_grind.schemas.profile import (
    CVProfileResponse,
    CVProfileUpsert,
    ExperienceWithStories,
    ProfileSnapshot,
    StoryDetail,
)
from offer_grind.schemas.story import StoryBulletPoint, StoryMetric


class ProfileService:
    """Aggregate views and fixed CV profile persistence for a user's career data."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def get_profile_snapshot(self, user_id: UUID) -> ProfileSnapshot:
        with open_tenant_session(self._session_factory, user_id) as session:
            cv_profile = session.scalar(
                select(CVProfile).where(CVProfile.user_id == user_id)
            )
            experiences = session.scalars(
                select(Experience)
                .where(Experience.user_id == user_id)
                .order_by(Experience.start_date.desc(), Experience.id.desc())
            ).all()
            stories = session.scalars(
                select(Story)
                .where(Story.user_id == user_id, Story.status != "archived")
                .order_by(Story.updated_at.desc(), Story.id.desc())
            ).all()

            stories_by_experience: dict[UUID, list[StoryDetail]] = defaultdict(list)
            for story in stories:
                stories_by_experience[story.experience_id].append(
                    _to_story_detail(story)
                )

            return ProfileSnapshot(
                cv_profile=(
                    CVProfileResponse.model_validate(cv_profile)
                    if cv_profile is not None
                    else None
                ),
                experiences=[
                    ExperienceWithStories.model_validate(experience).model_copy(
                        update={"stories": stories_by_experience.get(experience.id, [])}
                    )
                    for experience in experiences
                ],
            )

    def upsert_cv_profile(
        self,
        user_id: UUID,
        data: CVProfileUpsert,
    ) -> CVProfileResponse:
        serialized = data.model_dump(mode="json")
        with open_tenant_session(self._session_factory, user_id) as session:
            profile = session.scalar(
                select(CVProfile).where(CVProfile.user_id == user_id)
            )
            if profile is None:
                profile = CVProfile(user_id=user_id, **serialized)
                session.add(profile)
            else:
                for field, value in serialized.items():
                    setattr(profile, field, value)

            session.commit()
            session.refresh(profile)
            return CVProfileResponse.model_validate(profile)


def _to_story_detail(story: Story) -> StoryDetail:
    metrics = [StoryMetric.model_validate(metric) for metric in story.metrics]
    bullet_points = [
        StoryBulletPoint.model_validate(bullet_point)
        for bullet_point in story.bullet_points
    ]
    raw_notes = (
        story.raw_notes if story.status == "draft" and story.raw_notes.strip() else None
    )
    missing_fields = get_missing_ready_fields(
        situation=story.situation,
        task=story.task,
        action=story.action,
        result=story.result,
        has_metrics=bool(metrics),
        no_metrics=story.no_metrics,
    )
    return StoryDetail.model_validate(
        {
            "id": story.id,
            "title": story.title,
            "situation": story.situation,
            "task": story.task,
            "action": story.action,
            "result": story.result,
            "metrics": metrics,
            "bullet_points": bullet_points,
            "no_metrics": story.no_metrics,
            "raw_notes": raw_notes,
            "status": story.status,
            "updated_at": story.updated_at,
            "missing_fields": missing_fields,
        }
    )
