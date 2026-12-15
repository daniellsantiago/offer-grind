# interview-rat: context and decisions

**Project name:** interview-rat (repo/PyPI: `interview-rat`; Python module: `interview_rat`)
The name describes the user, someone obsessed with the hiring process, so it covers the whole future scope: stories, CVs, job pipeline and interview analysis.

Last discussion: 2026-12-15. Context document for planning the first task.

## Goal

A personal project to practice AI Engineering by building an LLM-powered career hub.
Principle: practice AI Engineering topics without forcing them. Understanding where a technique does NOT fit is worth more than forcing it in. Example: with at most 10 stories, there isn't enough volume to justify RAG now. RAG may fit future use cases, such as chatting with a job database.

## First version scope

1. **Interview → stories:** an LLM interviews the user, generates professional stories (STAR style) and saves them for later use.
2. **Tailored CV:** for a specific job posting, generate a PDF CV using the most relevant stories.

Inspiration: https://github.com/alemakray/prep-interview (an agent that runs inside Claude Code: AGENT.md, a steps/ folder with one instruction file per stage, templates). The difference: here the logic lives in code, not only in instructions/skills.
Ideas worth borrowing: never invent experience; CV suggestions that the user accepts or rejects, with only accepted ones going into the PDF.

## Confirmed decisions

- **Language:** Python.
- **Database:** Postgres in Docker (docker-compose), configured through environment variables, to make a future deploy easy.
- **Models:** local models for testing. For real use, reuse free or cheap tools I already have: opencode (free), Codex (Go plan), Antigravity (free), Gemini web and ChatGPT web.
- **Privacy:** not a major concern; personal use, not published.
- **Repository:** private until minimally useful. Open source later.
- **CV:** doesn't need to match my current template. Any layout that works well for ATS and human readers is fine.

## Recommended direction (discussed, not yet confirmed)

- **MCP first, API later.** Reason: the tools I already use (opencode, Codex CLI, Antigravity, Gemini CLI) support local MCP servers. The interview LLM then runs on their quota, with no API costs for me.
- **Service layer at the core.** Domain functions (save and list stories, generate CV...) live in a Python module. MCP and the future API are thin adapters on top of it.
- **Instructions (prompts) as versioned files in the repo**, not in the database. Reason: versioning, diffs and comparing prompt versions in evals. I had also considered the database.
- **Expose instructions through an MCP tool** (e.g. `get_instructions`), in addition to an MCP *prompt*. Prompt support varies across clients; every client supports tools. The same file serves MCP, the API and a custom agent.
- **CV with RenderCV** (https://github.com/rendercv/rendercv): YAML → PDF via Typst, ATS-friendly, with single-column themes (e.g. `engineeringresumes`, `classic`). Text fields support inline markdown only.
- **Separate fixed facts from generated content:**
  - Fixed facts (name, contact info, company, role, period, link, stack) are stored as data and go into the CV without passing through the LLM.
  - The LLM only selects and rewrites the bullets and the summary.
  - This implies two entities: **experiences** and **stories** (each story linked to an experience).
- **Possible starting point:** import the current CV (PDF). The LLM extracts the experiences and turns the bullets into story drafts, which the interview then deepens.

## Open questions

- Confirm or adjust the items in "Recommended direction".
- The interview flow: start from the current CV or from scratch, one conversation or several stages, and the criteria for a story to be "ready" to save.
- Which fields a story needs.
- Which local model to use for testing (e.g. via Ollama).
- The first everyday MCP client (opencode, Codex or Antigravity).

## Researched technical context (Dec 2026; re-verify before deciding based on this)

- **Claude (subscription):** using the subscription's OAuth login in third-party tools is prohibited. Programmatic use (Agent SDK, `claude -p`) draws from a separate monthly credit. Using an MCP server from inside Claude Desktop/Claude.ai is normal subscription usage.
- **OpenAI:** "Sign in with ChatGPT" lets Plus/Pro plan allowance be used in participating third-party tools (I didn't verify whether a personal app can participate). Simple path: call `codex exec` from Python.
- **ChatGPT web:** custom MCP connectors only on paid plans (Plus, Pro, Business...), not on Free or Go. They require a remote HTTPS server.
- **Gemini web:** accepts custom MCP servers with a personal account, but requires a public HTTPS server, Keep Activity turned on, and currently only works in English. Only feasible after a deploy with authentication.
- **opencode:** `opencode serve` exposes an HTTP API (OpenAPI) and `opencode run` runs non-interactively. This makes opencode's free models usable from Python, for evals or a custom agent. Caveat: free models change without notice, so record which model produced each result.
- **MCP sampling** (the server asking the client's LLM for completions) would be ideal, but client support is weak. Don't rely on it.

## AI Engineering opportunities that arise naturally

- Structured output: story schema and CV YAML, validated with Pydantic.
- Stateful conversational agent (the interview).
- Prompt versioning.
- CV faithfulness eval: every bullet must map to a real story (LLM as judge).
- Comparing local vs. remote models on the same eval.

## Future ideas (out of the first version)

- Personal job board for international jobs that accept Brazilians and pay in USD:
  - Collect from the public Greenhouse, Lever and Ashby APIs, using a list of companies.
  - Structured extraction and an "accepts Brazil" classifier, with a hand-labeled eval.
  - Alerts.
- Job-to-profile matching (embeddings, hybrid search, 👍/👎 feedback).
- Chatting with the job database: where RAG and tool-using agents genuinely make sense (compare vector search, text-to-SQL and hybrid).
- Interview analysis: transcription (e.g. local Whisper) and post-interview analysis that suggests new or better stories. Mind consent when recording.
- Deploy with authentication, to use it from Gemini web and other web clients.
