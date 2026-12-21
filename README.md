# offer-grind

Local MCP server backed by PostgreSQL to store professional experiences and iteratively build STAR behavioral stories.

## Local Setup

1. Start PostgreSQL:
   ```bash
   docker compose up -d
   ```

2. Create `.env` from the example configuration:
   ```bash
   cp .env.example .env
   ```

3. Install dependencies and apply database migrations:
   ```bash
   uv sync
   make migrate
   ```

4. Run the MCP server (streamable HTTP on `127.0.0.1:8000` by default):
   ```bash
   uv run offer-grind
   ```

## MCP Surface

### Tools
- `get_workflow_guide` — Load the official instructions for `profile_onboarding`, `refine_story`, or `tailor_cv_to_job`.
- `get_profile_snapshot` — Fetch all experiences with their non-archived stories (drafts include `raw_notes`, ready stories omit it) and `missing_fields` in a single call.
- `list_experiences` — List all professional experiences ordered from most recent to oldest.
- `save_experience` — Save a new professional experience.
- `update_experience` — Update an existing experience by `id`.
- `save_story` — Create a new STAR story (`draft` by default) linked to an `experience_id`.
- `list_stories` — List story summaries with optional `experience_id` and `status` filters.
- `get_story` — Fetch full story details (`include_raw_notes=False` by default).
- `update_story` — Save a snapshot to `story_revisions` and apply updates.

### Prompts
- `profile_onboarding` — Guide initial collection of experiences and story drafts.
- `refine_story` — Interview and iteratively refine a story for Senior SWE behavioral interviews.
- `tailor_cv_to_job` — Recommend the best stories per experience for a specific job description, with warnings and gaps.

## Development Checks

```bash
make fix    # Format and auto-fix with ruff
make check  # Run ruff check and pyright
```
