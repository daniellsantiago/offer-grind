from mcp.server import MCPServer

from offer_grind.mcp.handlers.experiences import register_experience_handlers
from offer_grind.services.experience_service import ExperienceService


def create_mcp_server(experience_service: ExperienceService) -> MCPServer:
    server = MCPServer("offer-grind")
    register_experience_handlers(server, experience_service)
    return server
