from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from offer_grind.models.experience import Experience
from offer_grind.schemas.experience import ExperienceCreate, ExperienceResponse


class ExperienceService:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def list_experiences(self) -> list[ExperienceResponse]:
        with self._session_factory() as session:
            stmt = select(Experience).order_by(
                Experience.start_date.desc(),
                Experience.id.desc(),
            )
            experiences = session.scalars(stmt).all()
            return [
                ExperienceResponse.model_validate(experience)
                for experience in experiences
            ]

    def create_experience(self, data: ExperienceCreate) -> ExperienceResponse:
        with self._session_factory() as session:
            experience = Experience(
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
