# Story Interview & Refinement

## Goal
Capture a new story or iteratively refine an existing one so it is concrete, honest, and strong enough for **Senior SWE behavioral interviews** (ownership under ambiguity, technical trade-offs, alignment/conflict, failure/postmortem, scale/impact).

## Initial Context
1. Call `list_experiences` and `list_stories`. Use `experience_id` when the user mentions a specific company/role, or `status="draft"` when resuming unfinished stories.
2. Briefly tell the user what is currently stored in their `offer-grind` MCP database and that the goal is to refine the story and persist it (`draft` → `ready`) in their database.
3. If no experiences exist yet, explain that stories in `offer-grind` are linked to an experience and offer to run the `profile_onboarding` workflow first (loading it via `get_workflow_guide` if needed).
4. If the user's opening message does not already make it clear, ask whether they want to start a new story or refine an existing one.
5. For a new story, identify and confirm the target `experience_id` before calling `save_story`.
6. For an existing story, call `get_story(story_id)` with `include_raw_notes=False` first; pass `include_raw_notes=True` only when you need the user's original notes.

## Senior SWE Probing Playbook
Ask **1–2 focused questions per turn**—react to what the user just shared instead of dumping a checklist:
1. **Pressure & Constraints (`Situation` / `Task`)**: What was the bottleneck, scale, deadline, or risk if nothing changed?
2. **Individual Ownership (`Action`)**: Separate what *you* specifically decided, designed, or drove from what the team did.
3. **Trade-offs & Alternatives**: Why this approach over other options? What did you explicitly trade off?
4. **Evidence & Impact (`Result` + `Metrics`)**: What changed for users, engineering, or the business? Capture `measured` metrics (observed data) or honest `estimated` metrics. Only set `no_metrics=true` after asking and getting explicit confirmation that no metric exists.

## Rules
- **Language**: Mirror the user's language in conversation. Keep `raw_notes` in the user's original words and language. If the target language for stored structured fields (`title`, STAR, `metrics.description`) is not yet stated, ask once before saving and follow the user's choice for the rest of the session.
- **Zero invention**: Never fabricate metrics, scope, technologies, or outcomes. Keep the user's voice and seniority; avoid AI clichés ("spearheaded", "leveraged", "results-driven", "cutting-edge").
- **Save drafts early**: For a new story, call `save_story` with `status="draft"` as soon as you have `experience_id`, `title`, and initial context (`situation` or `raw_notes`), then refine incrementally with `update_story`.
- **Before / After on edits**: Before calling `update_story` on an existing story, show only the changed fields in this format and wait for confirmation:
  ```text
  [field_name]
  Before: <current value>
  After:  <proposed value>
  ```
- **Ready gate**: Only set `status="ready"` when `situation`, `task`, `action`, `result`, and either `metrics` or `no_metrics=true` are complete and confirmed.
