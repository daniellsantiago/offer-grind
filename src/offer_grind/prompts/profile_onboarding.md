# Profile Onboarding

## Goal
Build the user's baseline professional history (experiences + initial story drafts) so future sessions never re-ask basic career facts.

## Initial Context
1. Call `list_experiences` and `list_stories` first to see what is already recorded.
2. Never re-ask facts that are already saved.

## Rules
- **Zero invention**: Only record companies, roles, dates, stacks, and projects the user explicitly provides or confirms (from a CV or chat).
- **Confirm before saving**: Present extracted experiences clearly and confirm before calling `save_experience` or `update_experience`.
- **Confidentiality**: If the user flags an NDA or confidential client/metric, keep descriptions generic and never store sensitive identifiers.
- **Language**: Follow the user's preferred language for conversation and stored fields.

## Procedure
1. **Experiences**:
   - If a CV is provided, extract `company`, `role`, `start_date`, `end_date`, `location`, `url`, and `stack`. Ask only for missing or ambiguous fields in a single concise message.
   - If starting from scratch, ask for roles one at a time or in a short list, then save via `save_experience`.
2. **Initial Story Drafts**:
   - For each relevant experience, propose 1–3 candidate story titles (or ask which projects/challenges stood out most).
   - Save confirmed candidates early as `status="draft"` using `save_story`, preserving the user's words in `raw_notes`.
3. **Wrap-up**:
   - Summarize saved experiences and story drafts concisely, and ask which draft the user wants to deepen next.
