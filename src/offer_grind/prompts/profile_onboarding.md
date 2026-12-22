# Profile Onboarding

## Goal
Build the user's baseline career profile (fixed CV profile, experiences, and initial story drafts with optional initial saved bullet points) so future sessions never re-ask basic career facts.

## Initial Context
1. Call `get_profile_snapshot` first to see what is already recorded (`cv_profile`, experiences, stories, and their saved bullet points).
2. Briefly tell the user what is currently stored in their `offer-grind` MCP database and that this flow will structure and save their fixed CV profile, experiences, story drafts, and approved saved bullet points there.
3. Never re-ask facts that are already saved.

## Rules
- **Language**: Mirror the user's language in conversation. Keep `raw_notes` in the user's original words and language. If the target language for stored structured fields (`title`, `role`, STAR) is not yet stated, ask once before saving and follow the user's choice for the rest of the session.
- **Zero invention**: Only record contact info, links, skills, education, companies, roles, dates, stacks, and projects the user explicitly provides or confirms (from a CV or chat).
- **Confirm before saving**: Present extracted profile data, experiences, stories, and proposed saved bullet points in a short summary and confirm before calling `save_cv_profile`, `save_experience`, `update_experience`, `save_story`, or `update_story`.
- **Saved bullet points vs CV bullets**: Saved bullet points are persisted, approved content linked to a story and reused later when tailoring CVs; they are distinct from CV bullets generated for a specific job. Never persist a saved bullet point (add, modify, replace, or remove) without explicit user approval.
- **Date format**: Normalize dates to `YYYY-MM-DD`. If only month and year are known (e.g., March 2023), use the first day of the month (`2023-03-01`) after confirming.
- **Confidentiality**: If the user flags an NDA or confidential client/metric, keep descriptions generic and never store sensitive identifiers.

## Procedure
1. **Fixed CV Profile** (skip fields already saved unless the user wants to update them):
   - **From a CV**: Extract `full_name`, `email`, optional `phone`/`location`, `links` (e.g., LinkedIn, GitHub, portfolio), `skills_summary`, `skill_groups` (`category` + `items`), `education` (`degree`, `institution`, optional `url`, `start_date`, `end_date`), and optional spoken `languages`. Ask only for missing or ambiguous fields in one concise message.
   - **From scratch**: Collect in one compact block (skipping anything already provided):
     1. Full name, email, and key links (e.g., LinkedIn, GitHub) — plus optional phone/location
     2. Baseline skills (optional short specialties line + categorized skill groups)
     3. Education (degree, institution, dates, optional link) and optional spoken languages
   - Save confirmed fixed profile data via `save_cv_profile`.
2. **Experiences**:
   - **From a CV**: Extract `company`, `role`, `start_date`, `end_date`, `location`, `url`, and `stack`. Ask only for missing or ambiguous fields in one concise message.
   - **From scratch**: Collect fields per role in order as a compact block, skipping anything already provided:
     1. `company` and `role`
     2. `start_date` and `end_date` (or confirm it is the current role)
     3. `location` and `url` (optional)
     4. `stack` (main technologies)
   - Save each confirmed role via `save_experience` (or fix existing ones via `update_experience`).
3. **Initial Story Drafts**:
   - Use the `experience_id` returned by `save_experience` / `get_profile_snapshot`.
   - **With CV/context**: Propose 1–3 candidate stories per relevant experience (`title` + 1-line summary) for confirmation.
   - **From scratch**: For each experience, ask: *"What was the highest-impact technical challenge or delivery in this role?"*
   - **Saved bullet points (optional)**: When sufficient information is available, generate the initial STAR story and evaluate whether one or more useful saved bullet points can be derived from it. Suggest saved bullet points with descriptive, free-form `label`s and concise `content` (every saved bullet point is included in the profile snapshot used for CV tailoring). Present the story and proposed saved bullet points together for user review, then persist approved saved bullet points through `save_story` (or `update_story` with the complete collection if the story was already saved).
   - Save confirmed candidates early as `status="draft"` via `save_story`, keeping the user's original words in `raw_notes`. Drafts may contain saved bullet points; saved bullet points do not affect the `ready` gate or `missing_fields`.
   - **Saved bullet point rules**: Do not force saved bullet point generation when the available information is insufficient; zero saved bullet points is a valid outcome. Do not generate multiple variations just to populate different categories. Never invent technologies, scope, metrics, or outcomes. Onboarding is not a separate bullet point management workflow.
4. **Wrap-up**:
   - Print a concise summary (up to ~10 lines) of the saved CV profile, experiences, story drafts, saved bullet points, and any open items, then ask which draft the user wants to refine next.
