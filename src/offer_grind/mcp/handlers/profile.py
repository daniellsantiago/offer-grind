from mcp.server import MCPServer

from offer_grind.auth.context import get_required_user_id
from offer_grind.schemas.profile import (
    CVProfileResponse,
    CVProfileUpsert,
    ProfileSnapshot,
)
from offer_grind.services.profile_service import ProfileService


def register_profile_handlers(
    server: MCPServer,
    profile_service: ProfileService,
) -> None:
    @server.tool()
    def get_profile_snapshot() -> ProfileSnapshot:
        """Get the user's fixed CV profile (if saved) and all experiences (most
        recent first), each with its non-archived stories in full, in a single
        call. Each story includes its saved bullet points (persisted, approved
        reusable content distinct from generated CV bullets). Draft stories
        include raw_notes when present; ready stories omit raw_notes. Each story
        includes missing_fields (empty when ready requirements are met).
        Experiences with no stories have an empty stories list."""
        return profile_service.get_profile_snapshot(get_required_user_id())

    @server.tool()
    def save_cv_profile(data: CVProfileUpsert) -> CVProfileResponse:
        """Create or update the user's fixed CV profile (header contact info,
        links, baseline skills summary/groups, education, and optional spoken
        languages)."""
        return profile_service.upsert_cv_profile(get_required_user_id(), data)
