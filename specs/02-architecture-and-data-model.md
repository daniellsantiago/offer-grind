# offer-machine: architecture and data model

**Date:** 2026-12-15
**Status:** accepted
**Builds on:** 01-initial-brief.md

## Architecture

- MCP first. An HTTP API or custom agent may come later on the same service layer.
- The LLM runs in the MCP client (Codex, opencode...). It handles setup, interviews, story edits and CV writing.
- The server stores data, validates input, serves instructions and generates PDFs.
- Instructions are versioned files in the repo, served through `get_instructions`.
- Layers: MCP server (thin adapter) → services (rules, transactions) → repositories (queries only, no commit) → Postgres.
- The MCP server only calls services, never repositories.
- No abstract repository interfaces and no generic `BaseRepository`.

## Workflows

1. **Setup:** the client reads my existing CVs, registers profile and experiences, and drafts stories. No import code. If the CVs disagree, it asks me which version is true.
2. **Interview:** the client deepens one story at a time.
3. **Story update:** the client shows before/after and saves once I approve.
4. **Base CVs:** I create a few reusable CVs, one per target role and primary stack.
5. **Job application:** the client recommends a base CV and points out gaps. I decide whether to reuse it or create a specific one.

## Data model

```sql
CREATE TABLE profile (
  id         int PRIMARY KEY DEFAULT 1 CHECK (id = 1),
  full_name  text NOT NULL,
  email      text NOT NULL,
  phone      text,
  location   text,
  links      jsonb NOT NULL DEFAULT '[]',
  education  jsonb NOT NULL DEFAULT '[]',
  skills     jsonb NOT NULL DEFAULT '[]',
  languages  jsonb NOT NULL DEFAULT '[]'
);

CREATE TABLE experiences (
  id          int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  company     text NOT NULL,
  role        text NOT NULL,
  location    text,
  start_date  date NOT NULL,
  end_date    date,
  url         text,
  stack       text[] NOT NULL DEFAULT '{}'
);

CREATE TABLE stories (
  id             int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  experience_id  int NOT NULL REFERENCES experiences(id),
  title          text NOT NULL,
  situation      text NOT NULL DEFAULT '',
  task           text NOT NULL DEFAULT '',
  action         text NOT NULL DEFAULT '',
  result         text NOT NULL DEFAULT '',
  metrics        jsonb NOT NULL DEFAULT '[]',
  no_metrics     boolean NOT NULL DEFAULT false,
  raw_notes      text NOT NULL DEFAULT '',
  status         text NOT NULL DEFAULT 'draft'
                 CHECK (status IN ('draft', 'ready', 'archived')),
  created_at     timestamptz NOT NULL DEFAULT now(),
  updated_at     timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE story_revisions (
  id          int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  story_id    int NOT NULL REFERENCES stories(id),
  snapshot    jsonb NOT NULL,
  created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE cvs (
  id               int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  target_role      text NOT NULL,
  primary_stack    text NOT NULL,
  is_base          boolean NOT NULL DEFAULT false,
  job_title        text,
  job_company      text,
  job_url          text,
  job_description  text,
  content          jsonb NOT NULL,
  sources          jsonb NOT NULL,
  pdf_path         text,
  created_at       timestamptz NOT NULL DEFAULT now(),
  updated_at       timestamptz NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX one_base_per_focus
  ON cvs (target_role, primary_stack) WHERE is_base;
```

- `experiences.end_date`: null means current job.
- `experiences.stack`: everything I actually used at that company.
- `stories.metrics`: list of `{value, description, source}`, where source is `measured` or `estimated`.
- `stories.no_metrics`: I was asked and there is no metric.
- `stories.raw_notes`: my original answers, in any language.
- `cvs.content`: what the client sent. `cvs.sources`: copy of the profile, experiences and stories used.
- `cvs.job_*`: optional, since base CVs have no job.

## Story rules

- `ready` requires all STAR fields plus at least one metric or `no_metrics = true`.
- An update that would leave a `ready` story incomplete is rejected.
- Every update saves the previous version to `story_revisions` in the same transaction.
- Stories are archived, not deleted.

## CV rules

- The client sends structured data. Company, role, dates and contact info come from the database.
- Only `ready` stories can be used. Every bullet references a story from the same experience.
- Every experience in a CV has at least one bullet. The server warns about experiences left out.
- Experience technologies must be in `experiences.stack`. Skills must be in the profile.
- Every generated CV is saved. I choose which ones become base CVs.
- Professional experience only, no personal projects.

```json
{
  "target_role": "Platform Engineer",
  "primary_stack": "Go",
  "summary": "...",
  "skills": ["Go", "Kubernetes"],
  "experiences": [
    {
      "experience_id": 1,
      "stack": ["Go", "Kubernetes", "Postgres"],
      "bullets": [{"story_id": 3, "text": "..."}]
    }
  ]
}
```

## Instruction guidelines

- Write stories in English. Never invent experience.
- Show me the final text and wait for approval before saving.
- Pick stories by similarity to the job's problems, then by impact. Never by technology.
- Technology only affects the order of skills and of each experience's stack.
- Default to a base CV. Suggest a specific one only when a story covers an important requirement that the base misses.
- Before generating a CV, list each job requirement and where the CV covers it.

## Stack

- Python 3.12+, `uv`
- Official MCP SDK v2 (`mcp`) over stdio. `FastMCP` is now `MCPServer`, so many tutorials are outdated.
- Pydantic, `pydantic-settings`
- Postgres in Docker, SQLAlchemy 2 (sync), `psycopg` 3, Alembic
- RenderCV, pinned version
- `pytest` against real Postgres, `ruff`, `pyright`

## Repo structure

```text
offer-machine/
├── specs/
├── instructions/
├── migrations/
├── src/offer_machine/
│   ├── mcp_server.py
│   ├── services/
│   ├── repositories/
│   ├── schemas.py
│   ├── models.py
│   ├── rendering.py
│   └── config.py
├── tests/
├── docker-compose.yml
└── pyproject.toml
```

Docker runs only Postgres. The MCP server runs directly on the machine.

## Deliveries

1. MCP server with profile, experience and story tools. Placeholder instructions.
2. First version of the instructions, tested with my real setup in a client.
3. CV: `cvs` table, RenderCV, CV tools and `cv.md`.

## Deferred

- Semantic search: base CVs should cover most jobs. If needed later, compare job to job with `pgvector`.
- `applications` table, job board, personal projects, interview tips, evals, HTTP API, custom agent.
