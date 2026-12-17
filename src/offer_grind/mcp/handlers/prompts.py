from importlib.resources import files

from mcp.server import MCPServer


def _load_prompt(filename: str) -> str:
    return (
        files("offer_grind.prompts")
        .joinpath(filename)
        .read_text(encoding="utf-8")
        .strip()
    )


def register_prompt_handlers(server: MCPServer) -> None:
    @server.prompt()
    def profile_onboarding() -> str:
        """Onboard professional experiences and initial STAR story drafts."""
        return _load_prompt("profile_onboarding.md")

    @server.prompt()
    def refine_story() -> str:
        """Interview and iteratively refine a STAR story for Senior SWE roles."""
        return _load_prompt("refine_story.md")
