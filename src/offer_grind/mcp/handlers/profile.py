from mcp.server import MCPServer

from offer_grind.auth.context import get_required_user_id
from offer_grind.schemas.profile import ProfileSnapshot
from offer_grind.services.profile_service import ProfileService


def register_profile_handlers(
    server: MCPServer,
    profile_service: ProfileService,
) -> None:
    @server.tool()
    def get_profile_snapshot() -> ProfileSnapshot:
        """Get all experiences (most recent first), each with its non-archived
        stories in full in a single call. Draft stories include raw_notes when
        present; ready stories omit raw_notes. Each story includes
        missing_fields (empty when ready requirements are met). Experiences
        with no stories have an empty stories list."""
        return profile_service.get_profile_snapshot(get_required_user_id())
