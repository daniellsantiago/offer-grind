from importlib.resources import files
from typing import Literal

WorkflowName = Literal["profile_onboarding", "refine_story"]

_WORKFLOW_FILES: dict[WorkflowName, str] = {
    "profile_onboarding": "profile_onboarding.md",
    "refine_story": "refine_story.md",
}


def load_prompt(workflow: WorkflowName) -> str:
    filename = _WORKFLOW_FILES[workflow]
    return (
        files("offer_grind.prompts")
        .joinpath(filename)
        .read_text(encoding="utf-8")
        .strip()
    )
