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
    server = MCPServer(
        "offer-grind",
        description=("Career experience and STAR behavioral interview story manager."),
        instructions=(
            "Manage the user's career experiences and STAR behavioral interview "
            "stories stored in their offer-grind MCP database.\n"
            "Always make it clear to the user that you are interacting with their "
            "offer-grind MCP database to retrieve, structure, and persist their "
            "experiences and stories (from draft to ready).\n"
            "Before guiding the user, proposing workflow steps, or calling any "
            "save_*/update_* tool, you MUST follow one of the official workflow "
            "guides (`profile_onboarding` or `refine_story`). If the workflow "
            "instructions are not already in the conversation (via an MCP prompt), "
            "call `get_workflow_guide` first:\n"
            "- `profile_onboarding`: when no experiences are recorded yet, or the "
            "user wants to onboard their career history/CV and initial story drafts.\n"
            "- `refine_story`: when the user wants to capture a new story for an "
            "existing experience or iteratively refine a story for Senior SWE "
            "interviews.\n"
            "Do not invent your own onboarding or interview checklists. Check "
            "`list_experiences`/`list_stories` and load the relevant guide via "
            "`get_workflow_guide`, briefly inform the user what is currently saved "
            "in offer-grind, and follow the loaded guide strictly."
        ),
    )
    register_experience_handlers(server, experience_service)
    register_story_handlers(server, story_service)
    register_prompt_handlers(server)
    return server
