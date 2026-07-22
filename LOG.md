# Session Log

Three lines per session. Written at the *end* of every session, before the commit.
Read the last entry at the *start* of every session — 5 minutes, not 20.

Format:
- **Did:** what actually happened
- **Broke:** what failed, or what I still don't understand
- **Next:** the exact next action, specific enough to start cold

---

## 2026-07-23 — Session 1

- **Did:** Repo + 9-month plan (`docs/plans/2026-07-23-applied-llm-engineer-curriculum-plan.md`).
  Picked the corpus: **docs for my daily stack — React, TypeScript, Node, MDN JavaScript.**
  Why: I know all four cold, so hand-labeling the Phase 1 eval set is fast. Bonus — the four
  sources share vocabulary with different meanings ("type", "ref", "module", "async"), so
  naive embedding search should confuse them, which gives me real failures to fix in Phase 3.
  Sparse-cloned react.dev (222 md files), wrote `scripts/ingest.py`, extracted 10 docs to
  `corpus/text/react/`.
- **Broke:** Two things, both from actually reading the output instead of trusting the counts.
  (1) Sorting alphabetically gave me 10 *blog posts* — dated announcements, useless for QA and
  poison in an eval set since the right answer changes over time. Real corpus is
  `reference` (126) + `learn` (52) = 178 docs; `blog` (24) should be excluded.
  (2) MDX components (`<Intro>`, `<Sandpack>`, `<Recipes>`) leak into the extracted text.
  Leaving that broken on purpose — the week-2 baseline is supposed to be beatable.
- **Next:** Add a `--include` filter to `scripts/ingest.py` so I can restrict to
  `reference/` and `learn/`, then re-run for the full 178 React docs. After that, add the
  TypeScript handbook (`microsoft/TypeScript-Website` → `packages/documentation/copy/en/`).
