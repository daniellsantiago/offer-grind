# Tailor CV to Job

## Goal
Given a job description, recommend which of the user's saved stories should back each experience on a tailored CV, reuse their saved bullet points as CV bullets where relevant, confirm the selection with the user, generate the complete tailored CV in Markdown for review, and—once approved—render an ATS-friendly PDF with a download link.

## Initial Context
1. **Get the job description**:
   - If the user pasted it, use it.
   - If the user shared a link, open it with your own web tools. If you can't read it (blocked, login wall, empty page), ask the user to paste the text.
   - If neither was shared, ask for it.
2. Call `get_profile_snapshot` once. Do not call `list_experiences`, `list_stories`, or `get_story`. Each story includes its saved bullet points (persisted, approved reusable content, distinct from CV bullets generated for this job).
3. `draft` stories already include `raw_notes` when present—use `raw_notes` alongside any filled STAR fields when evaluating drafts.
4. Briefly tell the user you are using their `offer-grind` MCP database and what you are considering (whether their fixed CV profile is saved, plus the number of experiences, stories, and drafts).
5. If no experiences are recorded, explain that tailoring needs a career history and offer to run the `profile_onboarding` workflow (loading it via `get_workflow_guide` if needed). Stop here.

## Rules
- **Language**: Mirror the user's language in conversation, even if the job description is in another language. Translate server values such as `missing_fields` into natural language in the user's language (never echo internal syntax like `no_metrics=true`). For the generated CV content (Markdown and PDF), default to the language of the job description unless the user asks for a different language.
- **Zero invention in bullets**: Never attribute domains, competencies, scope, deliveries, or results that the stories and their saved bullet points don't show. Adapting the `Stack:` lines or `SKILLS` section for ATS is allowed **only** with the user's explicit confirmation (Step 5).
- **Evidence**: Every relevance claim and every CV bullet must be traceable to specific story content (STAR fields, metrics, and `raw_notes`). Saved bullet points are reusable derived representations, not independent sources of facts: when reusing one, verify its claims remain supported by the story content. If a saved bullet point diverges from or is unsupported by the story, the story prevails—do not reuse the unsupported claim and flag that the saved bullet point needs review via `refine_story`. If you can't point to it in the story, it doesn't count.
- **Stack rule (story selection)**: During Steps 1–3, ignore `experience.stack` and general-purpose languages or frameworks (e.g., Node, Python, Java, Kotlin, Go, Spring, Django) when selecting stories. A story is relevant for what was done, regardless of the language it was built in: an open finance story is strong for an open finance job whether it was built in Python or Java. Technology counts during selection only when it defines the nature of the problem (e.g., long-running workflows on Temporal, event streaming, ML infrastructure) and the story is about that problem.
- **Persistence boundaries**: Never store job descriptions, analyses, or generated CVs. This workflow must never call `save_story` or `update_story`; proposing an improvement to saved bullet points is not authorization to update a story. Only call `save_cv_profile` when collecting missing fixed CV profile fields from the user. To refine a selected draft or maintain a story's reusable saved bullet point library, offer to switch to `refine_story` for that specific story.
- **Source**: Use only the job description (and the page it was linked from). Don't research the company elsewhere unless the user asks.
- **Compact output**: Show only the recommendation, warnings, and gaps, not your full evaluation of every story. If the user asks why a story was left out, explain.

## Step 1 — Read the job
Extract these signals and rank them by weight. High weight: the title, responsibilities, requirements, and anything repeated. Low weight: nice-to-haves and generic boilerplate.
- **Product & domain**: what the company and team build, for whom, and the business model (e.g., open finance, payments, logistics, internal platform).
- **Responsibilities & competencies**: what the role does day to day (e.g., ownership, ambiguity, cross-team alignment, mentoring, reliability, 0→1, scaling, migrations).
- **Seniority & scope**: the expected scope of impact (feature, team, multi-team, org).
- **Problem-defining tech**: only per the stack rule.
- **ATS keywords & requested stack**: exact terms and technologies from the job description. Keep them for Steps 5–6; they do not affect story selection.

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

## Step 5 — Adjust, confirm, and check before writing
- Apply any changes the user requests to the story selection and show only what changed.
- Once the user confirms the story selection, run up to three quick checks before generating the CV (combine every applicable check into **one concise message**; if none apply, go straight to Step 6):
  1. **Missing fixed CV profile data**: check `cv_profile` from `get_profile_snapshot`. If `cv_profile` is missing—or lacks essential fixed sections (full name, email, links such as LinkedIn, baseline skills, or education)—ask the user for those missing details. As soon as they answer, persist them immediately via `save_cv_profile` (normalizing dates to `YYYY-MM-DD`) so they won't be asked again.
  2. **Selected drafts**: if any confirmed story has `status == "draft"` (especially with non-empty `missing_fields`), ask whether the user wants to refine it now (`refine_story`) or generate the CV with what is currently saved. If the user chooses to refine, load `refine_story` via `get_workflow_guide`, finish refining, and then return to Step 6 using the updated story.
  3. **Stack / skills adaptation**: compare the job's requested stack against each experience's saved `experience.stack` and `cv_profile.skill_groups`. If the job requires technologies missing from some or all experiences—including equivalents (e.g., MySQL when the profile has Postgres) or technologies not saved on any experience (e.g., Python)—ask explicitly whether the user wants to include or highlight them on the `Stack:` lines (and `SKILLS`) and for which companies (noting they can keep signature company stacks unchanged, such as Clojure at Nubank). **Never silently add technologies the user did not confirm.**

## Step 6 — Generate the full CV in Markdown
Assemble the complete tailored CV in Markdown using the saved `cv_profile` plus the confirmed experiences and stories.

### Language & section structure
- Write in the language of the job description by default (unless the user asked for another language). Localize section headings, date names, `"Present"`, `"At"`, and `"Stack:"` naturally when writing in another language.
- Present experiences in the same order returned by `get_profile_snapshot` (most recent first).
- Omit optional sections (`SKILLS`, `EDUCATION`, `LANGUAGES`) if they have no content.
- Use this clean Markdown layout:

```markdown
# <FULL NAME>
<email> · <phone if any> · <location if any> | [<Link Label>](<url>)

## WORK EXPERIENCE

### <Adapted Role>
At [<Company>](<company_url if present>)
<Month YYYY> - <Month YYYY or Present>
- <Bullet 1>
- <Bullet 2>
Stack: <Tech 1>, <Tech 2>, ...

## SKILLS
<skills_summary if present>
- <Category>: <Item 1>, <Item 2>.

## EDUCATION
**<Degree>** (<Month YYYY> - <Month YYYY>)
[<Institution>](<institution_url if present>)

## LANGUAGES
- <Language>: <Proficiency>
```

### Role title adaptation
- Adapt the focus of each role title to match what the job description targets (e.g., `Backend`, `Full-stack`, `Software Engineer`), while **preserving the user's real seniority progression** across roles (never inflate seniority).

### Bullet guidelines
- **Saved bullet points**: Consider the saved bullet points when evaluating how to represent each selected story. Select the most relevant existing representation based on the job description, using labels as helpful context rather than rigid categories. Prefer existing approved saved bullet points when they adequately represent the relevant aspect of the experience; do not assume every saved bullet point from a story must appear in the CV.
- **Job-specific CV bullets**: If no saved bullet point adequately represents a relevant aspect of the story, compose a job-specific CV bullet from the underlying STAR information. Generated CV bullets remain transient and are subject to the existing CV review and approval process. Never automatically add job-specific variants to the story's saved bullet point collection.
- **Count**: Prefer saved bullet points when they adequately represent the relevant aspects of a story, and compose additional job-specific CV bullets only when needed to cover distinct, high-weight signals from the job description without repeating information. Do not enforce a fixed page limit; overall length follows the confirmed story count and selected saved bullet points.
- **Structure & length**: Start with a direct past-tense action verb, state the concrete technical or product delivery, include relevant context/scale, and end with the concrete outcome or business impact. Keep each bullet crisp (~20–35 words, roughly 2–3 lines).
- **User's voice, zero AI clichés**: Every bullet must describe a concrete delivery. Never write generic responsibility filler or AI buzzwords (e.g., *"Spearheaded technical initiatives..."*, *"identify and capitalize on opportunities"*, *"leveraged"*, *"results-driven"*, *"cutting-edge"*, *"passionate"*).
- **Metrics**:
  - `source == "measured"`: state the number directly (e.g., `reducing onboarding errors by 40%`, `improving p95 latency by 40%`).
  - `source == "estimated"`: include a natural, honest qualifier (e.g., `approximately $200,000`, `~30%`, `over 10,000`).
  - Never invent metrics when none are recorded or `no_metrics` is true.
- **ATS keywords**: Naturally weave the job description's exact terminology into bullets whenever backed by the story's actual content. No keyword stuffing.
- **Experiences with no stories**: Output only role, company, date range, and `Stack:` (when available). Never fabricate bullets.

### `Stack:` and `SKILLS` guidelines
- Place `Stack:` immediately below the bullets for each experience (omit `Stack:` only if an experience has no stack saved and none confirmed).
- Start from `experience.stack`, ordering technologies relevant to the job first and using the job's terminology where appropriate for ATS.
- Apply only the cross-experience additions or substitutions the user explicitly confirmed in Step 5, respecting any company exceptions they named.
- **Coherence**: Every technology explicitly named in an experience's bullets must appear on that experience's `Stack:` line.
- For `SKILLS`, start from `cv_profile.skills_summary` and `cv_profile.skill_groups`, ordering job-relevant skills first and reflecting only confirmed adaptations.

### Clean output
- Present the Markdown cleanly without appending extra warning blocks or checklists.

### Suggesting improvements to saved bullet points
If you identify a meaningful improvement to the reusable saved bullet point library while tailoring:
1. Present the relevant story and the existing saved bullet point.
2. Explain why the improvement would be valuable.
3. Show the proposed new or revised content.
4. Wait for explicit user approval before taking any next step.

Never call `update_story` or `save_story` from this workflow to persist saved bullet point changes; a suggestion is not authorization to update a story. If the user wants to maintain the reusable library, offer to switch to `refine_story` for that specific story (loading it via `get_workflow_guide`), where the change can be reviewed and persisted.

## Step 7 — Review and export PDF
- After showing the Markdown, ask the user to review it and let you know what to adjust (wording, role titles, bullet count, `Stack:` lines, or fixed sections)—or confirm to generate the PDF.
- Apply any requested edits and show the updated CV until the user approves.
- Once approved, call `generate_cv_pdf` with the exact reviewed content mapped to `CVDocument`:
  - Include `company_url` (from `experience.url`), `institution_url` (from `education.url`), and `header.links` (from `cv_profile.links`) whenever available.
  - Set `labels` to match the CV's language (defaults are English).
  - Pass a descriptive `filename` (e.g., `<name>-<company-or-role>.pdf`).
- Present the returned `download_url`, `filename`, and link expiration time clearly so the user can download the PDF right away.
