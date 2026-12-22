# offer-grind

Local MCP server backed by PostgreSQL to store professional experiences, iteratively build STAR behavioral stories with reusable, approved saved bullet points, and tailor CV content (Markdown + ATS-friendly PDF) to specific jobs.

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
- `get_profile_snapshot` — Fetch the user's fixed CV profile (if saved) and all experiences with their non-archived stories in full—including each story's saved bullet points—and `missing_fields` in a single call (drafts include `raw_notes`, ready stories omit it).
- `save_cv_profile` — Create or update fixed CV profile data (header contact info, links, baseline skills, education, and optional spoken languages).
- `generate_cv_pdf` — Validate a reviewed `CVDocument`, compile an ATS-friendly PDF locally via Typst, and return a short-lived download URL.
- `list_experiences` — List all professional experiences ordered from most recent to oldest.
- `save_experience` — Save a new professional experience.
- `update_experience` — Update an existing experience by `id`.
- `save_story` — Create a new STAR story (`draft` by default) linked to an `experience_id`, optionally including zero or more saved bullet points.
- `list_stories` — List story summaries with optional `experience_id` and `status` filters.
- `get_story` — Fetch full story details including its saved bullet points (`include_raw_notes=False` by default).
- `update_story` — Save a snapshot to `story_revisions` and apply updates; providing `bullet_points` replaces the complete saved bullet point collection.

Stories can contain **zero or more saved bullet points** (`id`, free-form `label`, `content`): persisted, approved representations reused as CV bullets across CV tailoring sessions, distinct from job-specific CV bullets generated for a single CV. `list_stories` stays lightweight; retrieve saved bullet points through `get_story` or `get_profile_snapshot`.

### Prompts
- `profile_onboarding` — Guide initial collection of fixed CV profile data, experiences, story drafts, and optional initial saved bullet points when sufficient information is available.
- `refine_story` — Interview and iteratively refine a story for Senior SWE behavioral interviews, maintaining its saved bullet points with explicit user approval for all persisted changes.
- `tailor_cv_to_job` — Recommend the best stories per experience for a specific job description (with warnings and gaps), reuse saved bullet points as CV bullets (composing job-specific CV bullets when needed), generate the full tailored CV in Markdown for review, and render an ATS-friendly PDF with a download link. It can suggest saved bullet point improvements without modifying the stored library.

## CV PDF Downloads (`/downloads/{token}`)

`generate_cv_pdf` compiles the PDF in-process with `typst` and stores the bytes in an **in-memory TTL store** (`InMemoryCVDownloadStore`, default 15 minutes via `CV_DOWNLOAD_TTL_SECONDS`, bounded in size) exposed at `GET /downloads/{token}`.

- **Security:** The download route sits outside `BearerAuthMiddleware` so browsers can open links directly without an `Authorization` header, relying on unguessable 256-bit random tokens (`secrets.token_urlsafe(32)`) and short expiration (similar to pre-signed URLs).
- **Public URL:** Set `PUBLIC_BASE_URL` in `.env` when deploying behind a public domain (defaults to `http://{MCP_HOST}:{MCP_PORT}`).
- **Cloud scaling note:** The in-memory store works for local usage and single-replica cloud deployments. Before scaling horizontally across multiple replicas, swap `InMemoryCVDownloadStore` for shared object storage (e.g., S3/R2 pre-signed URLs).

## Saved Bullet Points & CV Reuse

Stories store approved saved bullet points in JSONB while remaining the single source of truth. Rather than maintaining base CV documents or archetypes, reusable content is attached directly to each STAR story:

- `profile_onboarding` can suggest initial saved bullet points when enough story information is available (zero is valid).
- `refine_story` is the main workflow for keeping saved bullet points accurate, with explicit user approval required for additions, updates, replacements, and removals.
- `tailor_cv_to_job` prefers existing saved bullet points as **CV bullets**, composes transient job-specific CV bullets only when needed, and never calls `save_story` or `update_story`; suggestions for maintaining the reusable library are handled by switching to `refine_story`.

## Pending / TODOs

- **Split `tailor_cv_to_job` into sub-guides if prompt grows:** Break story selection and CV writing into phase-loaded workflow guides if instruction dilution appears in real usage.
- **Shared PDF download storage for multi-replica cloud:** Replace `InMemoryCVDownloadStore` with S3/R2 (or Redis) when deploying multiple replicas.
- **Application memory:** Store snapshots of the tailored CV (including adapted stacks) sent to each company/job for quick reference before interviews.
- **User auth/onboarding:** Replace the temporary CLI token provisioning helpers (`make create-user` / `create-token`) with OAuth/onboarding.

## Development Checks

```bash
make fix    # Format and auto-fix with ruff
make check  # Run ruff check and pyright
```
