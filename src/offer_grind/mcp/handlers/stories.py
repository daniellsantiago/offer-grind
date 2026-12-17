from uuid import UUID

from mcp.server import MCPServer

from offer_grind.auth.context import get_required_user_id
from offer_grind.schemas.story import (
    StoryCreate,
    StoryResponse,
    StoryStatus,
    StorySummary,
    StoryUpdate,
)
from offer_grind.services.story_service import StoryService


def register_story_handlers(
    server: MCPServer,
    story_service: StoryService,
) -> None:
    @server.tool()
    def save_story(data: StoryCreate) -> StoryResponse:
        """Create a new professional story (draft by default) for an experience."""
        return story_service.create_story(get_required_user_id(), data)

    @server.tool()
    def list_stories(
        experience_id: UUID | None = None,
        status: StoryStatus | None = None,
    ) -> list[StorySummary]:
        """List stories with optional experience_id and status filters."""
        return story_service.list_stories(
            get_required_user_id(),
            experience_id=experience_id,
            status=status,
        )

    @server.tool()
    def get_story(story_id: UUID, include_raw_notes: bool = False) -> StoryResponse:
        """Get story details by id. Set include_raw_notes=True to include raw_notes."""
        return story_service.get_story(
            get_required_user_id(),
            story_id,
            include_raw_notes=include_raw_notes,
        )

    @server.tool()
    def update_story(story_id: UUID, data: StoryUpdate) -> StoryResponse:
        """Save a revision snapshot of the current story, then apply updates."""
        return story_service.update_story(
            get_required_user_id(),
            story_id,
            data,
        )
