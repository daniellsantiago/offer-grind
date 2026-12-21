from pydantic import BaseModel, Field, field_validator

from offer_grind.schemas.profile import (
    LanguageProficiency,
    ProfileLink,
    SkillGroup,
)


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


def _optional_http_url(value: str | None) -> str | None:
    cleaned = _optional_trimmed(value)
    if cleaned is None:
        return None
    if not cleaned.startswith(("http://", "https://")):
        raise ValueError("URL must start with http:// or https://.")
    return cleaned


class CVHeader(BaseModel):
    full_name: str
    email: str
    phone: str | None = None
    location: str | None = None
    links: list[ProfileLink] = Field(default_factory=list)

    @field_validator("full_name", "email")
    @classmethod
    def validate_required_text(cls, value: str) -> str:
        return _require_non_empty(value)

    @field_validator("phone", "location")
    @classmethod
    def validate_optional_text(cls, value: str | None) -> str | None:
        return _optional_trimmed(value)


class CVExperience(BaseModel):
    role: str
    company: str
    company_url: str | None = None
    date_range: str
    bullets: list[str] = Field(default_factory=list)
    stack: list[str] = Field(default_factory=list)

    @field_validator("role", "company", "date_range")
    @classmethod
    def validate_required_text(cls, value: str) -> str:
        return _require_non_empty(value)

    @field_validator("company_url")
    @classmethod
    def validate_company_url(cls, value: str | None) -> str | None:
        return _optional_http_url(value)

    @field_validator("bullets", "stack")
    @classmethod
    def validate_string_list(cls, value: list[str]) -> list[str]:
        return [item.strip() for item in value if item.strip()]


class CVSkills(BaseModel):
    summary: str | None = None
    groups: list[SkillGroup] = Field(default_factory=list)

    @field_validator("summary")
    @classmethod
    def validate_summary(cls, value: str | None) -> str | None:
        return _optional_trimmed(value)


class CVEducation(BaseModel):
    degree: str
    institution: str
    institution_url: str | None = None
    date_range: str | None = None

    @field_validator("degree", "institution")
    @classmethod
    def validate_required_text(cls, value: str) -> str:
        return _require_non_empty(value)

    @field_validator("institution_url")
    @classmethod
    def validate_institution_url(cls, value: str | None) -> str | None:
        return _optional_http_url(value)

    @field_validator("date_range")
    @classmethod
    def validate_date_range(cls, value: str | None) -> str | None:
        return _optional_trimmed(value)


class CVSectionLabels(BaseModel):
    summary: str = "SUMMARY"
    work_experience: str = "WORK EXPERIENCE"
    company_prefix: str = "At"
    stack_label: str = "Stack"
    skills: str = "SKILLS"
    education: str = "EDUCATION"
    languages: str = "LANGUAGES"

    @field_validator(
        "summary",
        "work_experience",
        "company_prefix",
        "stack_label",
        "skills",
        "education",
        "languages",
    )
    @classmethod
    def validate_label(cls, value: str) -> str:
        return _require_non_empty(value)


class CVDocument(BaseModel):
    header: CVHeader
    summary: str | None = None
    experiences: list[CVExperience] = Field(min_length=1)
    skills: CVSkills | None = None
    education: list[CVEducation] = Field(default_factory=list)
    languages: list[LanguageProficiency] = Field(default_factory=list)
    labels: CVSectionLabels = Field(default_factory=CVSectionLabels)

    @field_validator("summary")
    @classmethod
    def validate_summary(cls, value: str | None) -> str | None:
        return _optional_trimmed(value)


class GeneratedCVResponse(BaseModel):
    download_url: str
    filename: str
    expires_in_seconds: int
    size_bytes: int
