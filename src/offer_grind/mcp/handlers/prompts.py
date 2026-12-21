from mcp.server import MCPServer

from offer_grind.prompts import WorkflowName, load_prompt


def register_prompt_handlers(server: MCPServer) -> None:
    @server.tool()
    def get_workflow_guide(workflow: WorkflowName) -> str:
        """Load workflow instructions for profile_onboarding, refine_story, or
        tailor_cv_to_job."""
        return load_prompt(workflow)

    @server.prompt()
    def profile_onboarding() -> str:
        """Onboard professional experiences and initial STAR story drafts."""
        return load_prompt("profile_onboarding")

    @server.prompt()
    def refine_story() -> str:
        """Interview and iteratively refine a STAR story for Senior SWE roles."""
        return load_prompt("refine_story")

    @server.prompt()
    def tailor_cv_to_job() -> str:
        """Recommend the best stories per experience for a job, generate the
        tailored CV in Markdown for review, and render an ATS-friendly PDF."""
        return load_prompt("tailor_cv_to_job")
