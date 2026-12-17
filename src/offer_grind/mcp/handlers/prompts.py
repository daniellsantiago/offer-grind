from mcp.server import MCPServer

from offer_grind.prompts import WorkflowName, load_prompt


def register_prompt_handlers(server: MCPServer) -> None:
    @server.tool()
    def get_workflow_guide(workflow: WorkflowName) -> str:
        """Load workflow instructions for profile_onboarding or refine_story."""
        return load_prompt(workflow)

    @server.prompt()
    def profile_onboarding() -> str:
        """Onboard professional experiences and initial STAR story drafts."""
        return load_prompt("profile_onboarding")

    @server.prompt()
    def refine_story() -> str:
        """Interview and iteratively refine a STAR story for Senior SWE roles."""
        return load_prompt("refine_story")
