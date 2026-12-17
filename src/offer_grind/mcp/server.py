from mcp.server import MCPServer

from offer_grind.mcp.handlers.experiences import register_experience_handlers
from offer_grind.mcp.handlers.prompts import register_prompt_handlers
from offer_grind.mcp.handlers.stories import register_story_handlers
from offer_grind.services.experience_service import ExperienceService
from offer_grind.services.story_service import StoryService


def create_mcp_server(
    experience_service: ExperienceService,
    story_service: StoryService,
) -> MCPServer:
    server = MCPServer("offer-grind")
    register_experience_handlers(server, experience_service)
    register_story_handlers(server, story_service)
    register_prompt_handlers(server)
    return server
