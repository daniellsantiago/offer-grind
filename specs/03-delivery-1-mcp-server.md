# Delivery 1: MCP server

**Status:** ready to start
**Depends on:** 02-architecture-and-data-model.md

## Goal

A local MCP server with working profile, experience and story tools, backed by Postgres. Instruction files only have placeholders.

## Scope

- Project setup: `uv`, `ruff`, `pyright`, `pytest`, `docker-compose.yml`
- Migrations for `profile`, `experiences`, `stories` and `story_revisions`
- Models, schemas, repositories and services
- MCP server over stdio

## Tools

| Tool | Behavior |
|---|---|
| `get_instructions` | Takes a workflow (`setup`, `interview`, `story_update`) and returns its file |
| `get_profile` | Returns the profile, or says it does not exist yet |
| `update_profile` | Creates or updates the profile |
| `list_experiences` | Returns all experiences with their ids |
| `save_experience` | Creates an experience |
| `update_experience` | Updates the given fields |
| `list_stories` | Returns id, title, experience and status, with optional filters |
| `get_story` | Returns the full story |
| `save_story` | Creates a story, as draft by default |
| `update_story` | Saves a revision, then updates the given fields |

Tool names, descriptions and errors also guide the LLM, so write them carefully. Errors must say what to fix: `Story can't be ready: missing result and metrics`.

## Implementation order

1. Project setup, Postgres and first migration
2. Experiences end to end, called from a real client
3. Profile
4. Stories, `ready` rule and revisions
5. `get_instructions` with placeholder files

## Tests

- A story can't be `ready` with a missing STAR field.
- A story can't be `ready` without a metric or `no_metrics = true`.
- Updating a story saves the previous version.
- A rejected update changes nothing and saves no revision.
- A story can't reference an experience that does not exist.
- `get_instructions` returns the right file and a clear error for an unknown workflow.

## Out of scope

CV tools, `cvs` table, RenderCV, real instruction content, evals.

## Done when

- Tests, `ruff` and `pyright` pass.
- Every tool works from a real MCP client with sample data.
- Data is still there in a new session.

## Notes

- With stdio, stdout belongs to the protocol. Send logs to stderr, including SQLAlchemy `echo`.
