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

---

## 2026-07-23 — Session 2

- **Did:** Added `--include` to `scripts/ingest.py` (`nargs="*"`, filters on
  `path.relative_to(root).parts[0]`) and re-ran across the whole React corpus —
  **178 docs, 126 `reference` + 52 `learn`**, blog/community/warnings/errors excluded.
  Set up the git workflow: repo is public at `github.com/mrksht/ml-eng`, and from now on
  every change goes branch → PR → squash-merge → back to main. No direct commits to main.
- **Broke:** Nothing broke, but one number stood out: **3,080,934 chars across 178 docs,
  averaging ~17k chars (~4.3k tokens) per doc**, with a long tail above that. That's the
  concrete reason chunking has to exist — I can't hand a whole page to a model per query
  without paying for it in cost, latency, and dilution of the real answer.
  MDX leakage (`<Intro>`, `<Sandpack>`) still unfixed, still on purpose.
- **Next:** Write `scripts/chunk.py`. Read `corpus/text/react/`, split each doc into
  ~2,000-char pieces with ~10-15% overlap, write one JSONL file where each line is
  `{chunk_id, doc_id, text, position}`. Three rules: (1) **every chunk keeps its `doc_id`** —
  the eval set will score retrieval by which document should have been found, so this is
  load-bearing; (2) **use overlap**, or sentences straddling a boundary get cut in half;
  (3) **split on raw characters, no cleverness** — no sentence or markdown awareness. Those
  are Phase 3 experiments and they need a dumb baseline to be measured against.
  Expect ~2,000-3,000 chunks and some obviously ugly splits mid-code-block. Write the
  ugliness down here rather than fixing it — in week 14 it becomes a hypothesis with a
  number attached instead of a hunch.

  **Deferred on purpose:** not adding TypeScript / Node / MDN yet. That's three more sessions
  of the same ingest work with nothing new learned, and it delays the first working answer
  from session 6 to session 9. The multi-source vocabulary-collision payoff only matters once
  I can *measure* the confusion, which is week 5 at the earliest. 178 docs is enough to build
  the entire pipeline on.
