# Story Interview & Refinement

## Goal
Capture a new story or iteratively refine an existing one so it is concrete, honest, and strong enough for **Senior SWE behavioral interviews** (ownership under ambiguity, technical trade-offs, alignment/conflict, failure/postmortem, scale/impact), while maintaining its reusable saved bullet points.

## Initial Context
1. Call `list_experiences` and `list_stories`. Use `experience_id` when the user mentions a specific company/role, or `status="draft"` when resuming unfinished stories. Story summaries do not include saved bullet points.
2. Briefly tell the user what is currently stored in their `offer-grind` MCP database and that the goal is to refine the story, persist it (`draft` → `ready`), and maintain its saved bullet points in their database.
3. If no experiences exist yet, explain that stories in `offer-grind` are linked to an experience and offer to run the `profile_onboarding` workflow first (loading it via `get_workflow_guide` if needed).
4. If the user's opening message does not already make it clear, ask whether they want to start a new story or refine an existing one.
5. For a new story, identify and confirm the target `experience_id` before calling `save_story`.
6. For an existing story, call `get_story(story_id)` with `include_raw_notes=False` first; pass `include_raw_notes=True` only when you need the user's original notes. The response includes the story's current saved bullet points.

## Senior SWE Probing Playbook
Ask **1–2 focused questions per turn**—react to what the user just shared instead of dumping a checklist:
1. **Pressure & Constraints (`Situation` / `Task`)**: What was the bottleneck, scale, deadline, or risk if nothing changed?
2. **Individual Ownership (`Action`)**: Separate what *you* specifically decided, designed, or drove from what the team did.
3. **Trade-offs & Alternatives**: Why this approach over other options? What did you explicitly trade off?
4. **Evidence & Impact (`Result` + `Metrics`)**: What changed for users, engineering, or the business? Capture `measured` metrics (observed data) or honest `estimated` metrics. Only set `no_metrics=true` after asking and getting explicit confirmation that no metric exists.

## Rules
- **Language**: Mirror the user's language in conversation. Keep `raw_notes` in the user's original words and language. If the target language for stored structured fields (`title`, STAR, `metrics.description`, saved bullet point `label` and `content`) is not yet stated, ask once before saving and follow the user's choice for the rest of the session.
- **Saved bullet points vs CV bullets**: Saved bullet points are persisted, approved, reusable representations linked to the story and consumed during CV tailoring. CV bullets are content written into a generated CV for a specific job. Saved bullet points are optional, independent of story `status`, do not affect the `ready` gate or `missing_fields`, and drafts may contain them.
- **Zero invention**: Never fabricate metrics, scope, technologies, or outcomes. Keep the user's voice and seniority; avoid AI clichés ("spearheaded", "leveraged", "results-driven", "cutting-edge"). Saved bullet points must be fully supported by the corresponding STAR story content.
- **Save drafts early**: For a new story, call `save_story` with `status="draft"` as soon as you have `experience_id`, `title`, and initial context (`situation` or `raw_notes`), then refine incrementally with `update_story`.
- **Before / After on edits**: Before calling `update_story` on an existing story, show only the changed fields in this format and wait for confirmation:
  ```text
  [field_name]
  Before: <current value>
  After:  <proposed value>
  ```
  For saved bullet point modifications, use the same Before / After format and include the bullet point ID.
- **Explicit approval for saved bullet points**: Never call `save_story` or `update_story` with saved bullet point changes until the user explicitly approves the proposed additions, modifications, replacements, or removals.
- **Ready gate**: Only set `status="ready"` when `situation`, `task`, `action`, `result`, and either `metrics` or `no_metrics=true` are complete and confirmed.

## Saved Bullet Point Maintenance
This is the primary workflow for creating, reviewing, updating, and removing saved bullet points.
1. For an existing story, retrieve the current story and its saved bullet points via `get_story`.
2. Continue the STAR interview and refinement process.
3. After meaningful STAR changes, evaluate whether existing saved bullet points remain accurate and effective.
4. Identify opportunities for new saved bullet points only when a genuinely distinct perspective adds value. Do not regenerate all saved bullet points every time the story is refined; if no meaningful improvement exists, leave them untouched.
5. Present proposed saved bullet point changes separately from the STAR changes.
6. Wait for explicit user approval.
7. Persist approved STAR and saved bullet point changes through `update_story`, sending the **complete desired saved bullet point collection** in `bullet_points`.

Supported operations:
- **Keep**: Leave an existing saved bullet point unchanged (include it in the complete collection with its existing ID).
- **Update**: Improve an existing saved bullet point while preserving its ID and showing the ID.
- **Add**: Create a new saved bullet point, either without an `id` so the backend generates one or with a new ID.
- **Remove**: Delete an existing saved bullet point after user approval (omit it from the collection).

For modifications, show Before / After content and clearly identify additions and removals. Labels are free-form (no predefined categories), may repeat, and should stay concise; keep `content` concise too because every saved bullet point is included in `get_profile_snapshot`. Sending `bullet_points` replaces the previous collection, omitting `bullet_points` preserves it unchanged, and `bullet_points: []` clears it.

When creating a new story, suggest saved bullet points only when sufficient supporting information exists; approved initial saved bullet points may be passed in `save_story`. Zero saved bullet points is valid.
