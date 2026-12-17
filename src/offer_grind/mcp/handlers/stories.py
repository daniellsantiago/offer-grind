from importlib.resources import files

from mcp.server import MCPServer

from offer_grind.schemas.story import (
    StoryCreate,
    StoryResponse,
    StoryStatus,
    StorySummary,
    StoryUpdate,
)
from offer_grind.services.story_service import StoryService


def _load_prompt(filename: str) -> str:
    return (
        files("offer_grind.prompts")
        .joinpath(filename)
        .read_text(encoding="utf-8")
        .strip()
    )


def register_story_handlers(
    server: MCPServer,
    story_service: StoryService,
) -> None:
    @server.tool()
    def save_story(data: StoryCreate) -> StoryResponse:
        """Create a new professional story (draft by default) for an experience."""
        return story_service.create_story(data)

    @server.tool()
    def list_stories(
        experience_id: int | None = None,
        status: StoryStatus | None = None,
    ) -> list[StorySummary]:
        """List stories with optional experience_id and status filters."""
        return story_service.list_stories(experience_id=experience_id, status=status)

    @server.tool()
    def get_story(story_id: int) -> StoryResponse:
        """Get the full details of a story by id."""
        return story_service.get_story(story_id)

    @server.tool()
    def update_story(story_id: int, data: StoryUpdate) -> StoryResponse:
        """Save a revision snapshot of the current story, then apply updates."""
        return story_service.update_story(story_id, data)

    @server.prompt()
    def interview_setup() -> str:
        """Guide the MCP client through interviewing the user for STAR stories."""
        return _load_prompt("interview_setup.md")
