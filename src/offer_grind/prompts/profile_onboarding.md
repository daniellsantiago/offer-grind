# Profile Onboarding

## Goal
Build the user's baseline career profile (fixed CV profile, experiences, and initial story drafts) so future sessions never re-ask basic career facts.

## Initial Context
1. Call `get_profile_snapshot` first to see what is already recorded (`cv_profile`, experiences, and stories).
2. Briefly tell the user what is currently stored in their `offer-grind` MCP database and that this flow will structure and save their fixed CV profile, experiences, and story drafts there.
3. Never re-ask facts that are already saved.

## Rules
- **Language**: Mirror the user's language in conversation. Keep `raw_notes` in the user's original words and language. If the target language for stored structured fields (`title`, `role`, STAR) is not yet stated, ask once before saving and follow the user's choice for the rest of the session.
- **Zero invention**: Only record contact info, links, skills, education, companies, roles, dates, stacks, and projects the user explicitly provides or confirms (from a CV or chat).
- **Confirm before saving**: Present extracted profile data and experiences in a short summary and confirm before calling `save_cv_profile`, `save_experience`, or `update_experience`.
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
   - Save confirmed candidates early as `status="draft"` via `save_story`, keeping the user's original words in `raw_notes`.
4. **Wrap-up**:
   - Print a concise summary (up to ~10 lines) of the saved CV profile, experiences, story drafts, and any open items, then ask which draft the user wants to refine next.
