from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from offer_grind.database import open_tenant_session
from offer_grind.models.experience import Experience
from offer_grind.schemas.experience import (
    ExperienceCreate,
    ExperienceResponse,
    ExperienceUpdate,
)


class ExperienceService:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def list_experiences(self, user_id: UUID) -> list[ExperienceResponse]:
        with open_tenant_session(self._session_factory, user_id) as session:
            stmt = (
                select(Experience)
                .where(Experience.user_id == user_id)
                .order_by(
                    Experience.start_date.desc(),
                    Experience.id.desc(),
                )
            )
            experiences = session.scalars(stmt).all()
            return [
                ExperienceResponse.model_validate(experience)
                for experience in experiences
            ]

    def create_experience(
        self,
        user_id: UUID,
        data: ExperienceCreate,
    ) -> ExperienceResponse:
        with open_tenant_session(self._session_factory, user_id) as session:
            experience = Experience(
                user_id=user_id,
                company=data.company,
                role=data.role,
                location=data.location,
                start_date=data.start_date,
                end_date=data.end_date,
                url=data.url,
                stack=data.stack,
            )
            session.add(experience)
            session.commit()
            session.refresh(experience)
            return ExperienceResponse.model_validate(experience)

    def update_experience(
        self,
        user_id: UUID,
        experience_id: UUID,
        data: ExperienceUpdate,
    ) -> ExperienceResponse:
        with open_tenant_session(self._session_factory, user_id) as session:
            stmt = select(Experience).where(
                Experience.id == experience_id,
                Experience.user_id == user_id,
            )
            experience = session.scalar(stmt)
            if experience is None:
                raise ValueError(f"Experience {experience_id} not found.")

            updates = data.model_dump(exclude_unset=True)
            if not updates:
                return ExperienceResponse.model_validate(experience)

            next_start_date = updates.get("start_date", experience.start_date)
            next_end_date = updates.get("end_date", experience.end_date)
            if next_end_date is not None and next_end_date < next_start_date:
                raise ValueError(
                    "end_date must be greater than or equal to start_date."
                )

            for field, value in updates.items():
                setattr(experience, field, value)

            session.commit()
            session.refresh(experience)
            return ExperienceResponse.model_validate(experience)
