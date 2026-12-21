# offer-grind

Local MCP server backed by PostgreSQL to store professional experiences, iteratively build STAR behavioral stories, and tailor CV content (Markdown + ATS-friendly PDF) to specific jobs.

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
- `get_profile_snapshot` — Fetch the user's fixed CV profile (if saved) and all experiences with their non-archived stories (drafts include `raw_notes`, ready stories omit it) and `missing_fields` in a single call.
- `save_cv_profile` — Create or update fixed CV profile data (header contact info, links, baseline skills, education, and optional spoken languages).
- `generate_cv_pdf` — Validate a reviewed `CVDocument`, compile an ATS-friendly PDF locally via Typst, and return a short-lived download URL.
- `list_experiences` — List all professional experiences ordered from most recent to oldest.
- `save_experience` — Save a new professional experience.
- `update_experience` — Update an existing experience by `id`.
- `save_story` — Create a new STAR story (`draft` by default) linked to an `experience_id`.
- `list_stories` — List story summaries with optional `experience_id` and `status` filters.
- `get_story` — Fetch full story details (`include_raw_notes=False` by default).
- `update_story` — Save a snapshot to `story_revisions` and apply updates.

### Prompts
- `profile_onboarding` — Guide initial collection of fixed CV profile data, experiences, and story drafts.
- `refine_story` — Interview and iteratively refine a story for Senior SWE behavioral interviews.
- `tailor_cv_to_job` — Recommend the best stories per experience for a specific job description (with warnings and gaps), generate the full tailored CV in Markdown for review, and render an ATS-friendly PDF with a download link.

## CV PDF Downloads (`/downloads/{token}`)

`generate_cv_pdf` compiles the PDF in-process with `typst` and stores the bytes in an **in-memory TTL store** (`InMemoryCVDownloadStore`, default 15 minutes via `CV_DOWNLOAD_TTL_SECONDS`, bounded in size) exposed at `GET /downloads/{token}`.

- **Security:** The download route sits outside `BearerAuthMiddleware` so browsers can open links directly without an `Authorization` header, relying on unguessable 256-bit random tokens (`secrets.token_urlsafe(32)`) and short expiration (similar to pre-signed URLs).
- **Public URL:** Set `PUBLIC_BASE_URL` in `.env` when deploying behind a public domain (defaults to `http://{MCP_HOST}:{MCP_PORT}`).
- **Cloud scaling note:** The in-memory store works for local usage and single-replica cloud deployments. Before scaling horizontally across multiple replicas, swap `InMemoryCVDownloadStore` for shared object storage (e.g., S3/R2 pre-signed URLs).

## Pending / TODOs

- **Validate story selection (`tailor_cv_to_job` Stage 1):** Test against 3–5 real past job applications and compare recommendations with manual choices.
- **ATS research & CV template refinement:** Research optimal ATS structure/sections (e.g., top summary, page length 1 vs. 2 pages, layout tweaks) and evolve the `CVDocument` schema / Typst template if needed.
- **Split `tailor_cv_to_job` into sub-guides if prompt grows:** Break story selection and CV writing into phase-loaded workflow guides if instruction dilution appears in real usage.
- **Shared PDF download storage for multi-replica cloud:** Replace `InMemoryCVDownloadStore` with S3/R2 (or Redis) when deploying multiple replicas.
- **CV reuse (base CVs / approved bullets):** Evaluate saving base CV versions by archetype (e.g., Backend, Full-stack) or polished bullets linked to STAR stories without drifting from stories as the source of truth.
- **Application memory:** Store snapshots of the tailored CV (including adapted stacks) sent to each company/job for quick reference before interviews.
- **User auth/onboarding:** Replace the temporary CLI token provisioning helpers (`make create-user` / `create-token`) with OAuth/onboarding.

## Development Checks

```bash
make fix    # Format and auto-fix with ruff
make check  # Run ruff check and pyright
```
