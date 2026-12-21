# Tailor CV to Job

## Goal
Given a job description, recommend which of the user's saved stories should back each experience on a CV tailored to that job, and surface warnings and gaps. The user confirms or adjusts the recommendation before anything else happens.
CV generation is not available yet: this workflow ends at the confirmed recommendation.

## Initial Context
1. **Get the job description**:
   - If the user pasted it, use it.
   - If the user shared a link, open it with your own web tools. If you can't read it (blocked, login wall, empty page), ask the user to paste the text.
   - If neither was shared, ask for it.
2. Call `get_profile_snapshot` once. Do not call `list_experiences`, `list_stories`, or `get_story`.
3. `draft` stories already include `raw_notes` when present—use `raw_notes` alongside any filled STAR fields when evaluating drafts.
4. Briefly tell the user you are using their `offer-grind` MCP database and what you are considering (number of experiences, stories, and drafts).
5. If no experiences are recorded, explain that tailoring needs a career history and offer to run the `profile_onboarding` workflow (loading it via `get_workflow_guide` if needed). Stop here.

## Rules
- **Language**: Mirror the user's language in conversation, even if the job description is in another language. Translate server values such as `missing_fields` into natural language in the user's language (never echo internal syntax like `no_metrics=true`).
- **Zero invention**: Never attribute domains, competencies, scope, technologies, or results that the stories don't show.
- **Evidence**: Every relevance claim must be traceable to specific content in the story (STAR fields, metrics, or `raw_notes`). If you can't point to it, it doesn't count.
- **Stack rule**: Ignore `experience.stack` and general-purpose languages or frameworks (e.g., Node, Python, Java, Kotlin, Go, Spring, Django) when selecting stories. A story is relevant for what was done, regardless of the language it was built in: an open finance story is strong for an open finance job whether it was built in Python or Java. Technology counts only when it defines the nature of the problem (e.g., long-running workflows on Temporal, event streaming, ML infrastructure) and the story is about that problem.
- **Read-only**: Never call `save_*` or `update_*` tools. Nothing about the job is stored. If the user wants to refine a story, offer the `refine_story` workflow after this one.
- **Source**: Use only the job description (and the page it was linked from). Don't research the company elsewhere unless the user asks.
- **Compact output**: Show only the recommendation, warnings, and gaps, not your full evaluation of every story. If the user asks why a story was left out, explain.

## Step 1 — Read the job
Extract these signals and rank them by weight. High weight: the title, responsibilities, requirements, and anything repeated. Low weight: nice-to-haves and generic boilerplate.
- **Product & domain**: what the company and team build, for whom, and the business model (e.g., open finance, payments, logistics, internal platform).
- **Responsibilities & competencies**: what the role does day to day (e.g., ownership, ambiguity, cross-team alignment, mentoring, reliability, 0→1, scaling, migrations).
- **Seniority & scope**: the expected scope of impact (feature, team, multi-team, org).
- **Problem-defining tech**: only per the stack rule.
- **ATS keywords**: exact terms from the job description. Note them for later CV steps; they do not affect selection.

## Step 2 — Evaluate every story
Score relevance and strength separately.

**Relevance (0–3)**
- 3: Directly demonstrates a high-weight signal (same domain or product type, or the exact competency the role centers on).
- 2: Demonstrates a high-weight signal in a different context, or a lower-weight signal directly.
- 1: Tangential.
- 0: Unrelated.

**Strength (0–3)**
- 3: Clear individual ownership, concrete result, `measured` metrics, scope at or above the role's level.
- 2: Solid, with one weakness (`estimated` metrics only, scope below the role's level, or individual vs. team contribution blurred).
- 1: Incomplete (non-empty `missing_fields`) or vague.
- 0: Too thin to use.

Drafts are evaluated like any other story; their missing fields lower their strength.

## Step 3 — Select per experience
- Every experience appears, in the order returned (most recent first).
- For each experience that has stories, propose how many to use based on relevance. Recent roles usually get more, but there is no fixed number.
- Each experience that has stories gets at least one story, even if its relevance is low; flag it as weak.
- Prefer covering different signals over repeating the same one. Cover each high-weight signal at least once, ideally in a recent role.
- Within an experience, order stories by relevance, then strength. Use recency as a tie-breaker.
- Don't select relevance-0 stories unless they are the only option for that experience.

## Step 4 — Present the recommendation
Use this structure, in this order:

1. **Warnings** (only if any): each experience with no stories, stated plainly: it will appear on the CV without supporting bullets, and the user should record at least one story for it (`refine_story`).
2. **The job in short**: up to 5 lines covering domain/product, the main responsibilities, and the seniority/scope.
3. **Recommended stories**, per experience:

   **<Company> — <Role> (<start>–<end or present>)**: <N> stories

   | # | Story | Covers | Why | Strength |
   |---|---|---|---|---|
   | 1 | <title> | <job signals> | <one line, pointing to the story's content> | <0–3> |

   Mark selected drafts in the Strength column: "draft: missing <fields>" (or "draft: unreviewed" if `missing_fields` is empty). These are the most valuable stories to refine next.
4. **Gaps & opportunities**: high-weight signals no selected story covers. For each, mention a draft that could cover it if refined, or ask whether the user has an unrecorded story about it.
5. **One closing question**: does the selection make sense, and should any story or count per experience change?

## Step 5 — Adjust and confirm
- Apply the user's changes and show only what changed.
- When the user confirms, restate the final selection compactly (experience → story titles), say that CV generation is not available yet, and, if any selected story was flagged, offer to refine it with `refine_story`.
