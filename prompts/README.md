# Prompts

**Unused draft prompts only.** The runtime app and offline export use a **deterministic mock report** (`deterministic_mock_v1`) and **do not call an LLM**.

These files remain as optional future drafts. **Enforcement lives in schema validation** (`docs/report-schema.md`), not in prompts.

## Files

| File | Purpose |
|------|---------|
| `timeline-report-prompt.md` | Draft dossier sections (not used at runtime) |
| `franchise-impact-prompt.md` | Optional ≤3-team prose helper (not used at runtime) |
| `confidence-rating-prompt.md` | Confidence enum rationale (not used at runtime) |

## If these drafts are ever revisited

- Request **JSON matching `TimelineReport`**
- Pass deterministic `what_changed` as read-only context
- Include locked assumptions: dossier through 2022–23; fallout through 2024–25; stay-with-drafter; no exceptions
- Never ask a model to simulate seasons or invent real Top 3 history
- Prefer keeping the product on the deterministic mock — no live LLM dependency in MVP
