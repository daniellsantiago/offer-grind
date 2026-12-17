from mcp.server import MCPServer

from offer_grind.schemas.experience import ExperienceResponse
from offer_grind.services.experience_service import ExperienceService


def register_experience_handlers(
    server: MCPServer,
    experience_service: ExperienceService,
) -> None:
    @server.tool()
    def list_experiences() -> list[ExperienceResponse]:
        """List all professional experiences ordered from most recent to oldest."""
        return experience_service.list_experiences()
