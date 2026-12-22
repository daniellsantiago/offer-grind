from mcp.server import MCPServer

from offer_grind.mcp.handlers.cv import register_cv_handlers
from offer_grind.mcp.handlers.experiences import register_experience_handlers
from offer_grind.mcp.handlers.profile import register_profile_handlers
from offer_grind.mcp.handlers.prompts import register_prompt_handlers
from offer_grind.mcp.handlers.stories import register_story_handlers
from offer_grind.services.cv_service import CVService
from offer_grind.services.experience_service import ExperienceService
from offer_grind.services.profile_service import ProfileService
from offer_grind.services.story_service import StoryService


def create_mcp_server(
    experience_service: ExperienceService,
    story_service: StoryService,
    profile_service: ProfileService,
    cv_service: CVService,
) -> MCPServer:
    server = MCPServer(
        "offer-grind",
        description=(
            "Career experience, STAR behavioral interview story, and saved bullet "
            "point manager."
        ),
        instructions=(
            "Manage the user's career experiences and STAR behavioral interview "
            "stories (including their reusable saved bullet points, which are "
            "persisted, approved content distinct from generated CV bullets) stored "
            "in their offer-grind MCP database, and tailor their CV to specific "
            "jobs.\n"
            "Always make it clear to the user that you are interacting with their "
            "offer-grind MCP database to retrieve, structure, and persist their "
            "experiences, stories, and saved bullet points (from draft to ready).\n"
            "Persist changes to saved bullet points only after explicit user "
            "approval in the conversation; a suggestion is not authorization. "
            "`tailor_cv_to_job` must never call `save_story` or `update_story`.\n"
            "Before guiding the user, proposing workflow steps, or calling "
            "`get_profile_snapshot`, `generate_cv_pdf`, or any `save_*`/`update_*` "
            "tool, you MUST follow one of the official workflow guides "
            "(`profile_onboarding`, `refine_story`, or `tailor_cv_to_job`). If the "
            "workflow instructions are not already in the conversation (via an MCP "
            "prompt), call `get_workflow_guide` first:\n"
            "- `profile_onboarding`: when no experiences are recorded yet, or the "
            "user wants to onboard their career history/CV and initial story drafts "
            "(with optional initial saved bullet points when enough information is "
            "available).\n"
            "- `refine_story`: when the user wants to capture a new story for an "
            "existing experience, iteratively refine a story for Senior SWE "
            "interviews, or maintain its saved bullet points.\n"
            "- `tailor_cv_to_job`: when the user shares a job description or job "
            "link, or asks for a CV or story selection for a specific job.\n"
            "Do not invent your own onboarding, interview, or tailoring checklists. "
            "Load the relevant guide via `get_workflow_guide`, check what is "
            "currently saved in offer-grind as the guide instructs, briefly inform "
            "the user, and follow the loaded guide strictly."
        ),
    )
    register_experience_handlers(server, experience_service)
    register_story_handlers(server, story_service)
    register_profile_handlers(server, profile_service)
    register_cv_handlers(server, cv_service)
    register_prompt_handlers(server)
    return server
