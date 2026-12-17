from mcp.server import MCPServer

from offer_grind.schemas.experience import (
    ExperienceCreate,
    ExperienceResponse,
    ExperienceUpdate,
)
from offer_grind.services.experience_service import ExperienceService


def register_experience_handlers(
    server: MCPServer,
    experience_service: ExperienceService,
) -> None:
    @server.tool()
    def list_experiences() -> list[ExperienceResponse]:
        """List all professional experiences ordered from most recent to oldest."""
        return experience_service.list_experiences()

    @server.tool()
    def save_experience(data: ExperienceCreate) -> ExperienceResponse:
        """Save a new professional experience to the database."""
        return experience_service.create_experience(data)

    @server.tool()
    def update_experience(
        experience_id: int,
        data: ExperienceUpdate,
    ) -> ExperienceResponse:
        """Update an existing professional experience by id."""
        return experience_service.update_experience(experience_id, data)
