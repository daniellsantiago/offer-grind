from datetime import date

from pydantic import BaseModel, ConfigDict


class ExperienceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company: str
    role: str
    location: str | None
    start_date: date
    end_date: date | None
    url: str | None
    stack: list[str]
