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

---

## 2026-07-23 — Session 3

- **Did:** Wrote `scripts/chunk.py` — fixed-size sliding window over each doc's raw
  characters (2000-char chunks, 300-char overlap, no sentence/markdown awareness).
  Every chunk carries `doc_id`, `title`, `position`, and `start_char` forward from the
  manifest so it can always be traced back to its source document.
  Ran it on the React manifest: **178 docs → 1,871 chunks (~10.5 chunks/doc)**.
  Verified the overlap is exact — the last 300 chars of one chunk match the first 300
  of the next, byte-for-byte — and start_char values (0, 1700, ...) confirm the window
  math (2000 - 300 = 1700 step).
  Added `corpus/chunks/` to `.gitignore` before committing anything — it's regenerable
  from `corpus/text/` via this script, same as `corpus/raw/` and `corpus/text/` already are,
  and with 15% overlap by design it would otherwise bloat a public repo with duplicated text.
- **Broke:** Nothing — the sanity checks (chunk count in expected range, exact overlap
  match) both passed on the first run. Haven't yet eyeballed chunks that land mid-code-block
  or mid-table, which is the ugliness I expect to find (fixed-size splitting doesn't know
  what a code fence is). Worth a quick look next session before moving on to embeddings.
- **Next:** Embeddings. Write `scripts/embed.py`: read `corpus/chunks/react.jsonl`, call an
  embedding model (hosted API or local `sentence-transformers`) on each chunk's `text`, and
  save the resulting vectors to disk alongside their `chunk_id` — probably a `.npy` array
  plus a parallel list of chunk_ids, or one file that keeps both together. Decide API vs.
  local at the start of that session, not before: API is faster to get working, local is
  free and offline. Either is fine for 1,871 chunks; don't overthink it.

---

## 2026-07-24 — Session 4

- **Did:** Set up `.venv` (project has no shared Python env yet — worth doing before the
  dependency list grows through the rest of Phase 1-2) and `requirements.txt`
  (`sentence-transformers`, `numpy`). Chose **local embeddings over a hosted API** —
  free, no key to manage, no rate limit to think about, and 1,871 chunks encodes in ~6s
  on CPU so speed was never the bottleneck. Model: `all-MiniLM-L6-v2` (384-dim).
  Wrote `scripts/embed.py`: reads the chunk JSONL, encodes every chunk's `text` in
  batches, writes `corpus/embeddings/react.npy` (the vectors) and
  `corpus/embeddings/react.ids.jsonl` (parallel `chunk_id`/`doc_id` list, same row order).
  Ran it: **shape (1871, 384)** — exactly the chunk count and the model's output size.
  Added `corpus/embeddings/` to `.gitignore`, same reasoning as `chunks/` — regenerable,
  and vectors are pure binary noise in a diff, no reason to version them.
- **Broke:** Nothing, but one thing worth remembering: **every vector has norm 1.0** —
  this model outputs pre-normalized embeddings. That means cosine similarity in the
  search script is just a plain dot product, no separate normalization step needed.
  Spot-checked row 500 by hand: its `chunk_id` exists in the chunks file, its `doc_id`
  matches, and the vector/id arrays are the same length — lockstep looks solid, not just
  shape-matching.
  Never did eyeball the mid-code-block chunk ugliness flagged last session. Deferring
  again, on purpose — it's still a "confirm and move on" task, not urgent, and embeddings
  were the higher-value use of the hour.
- **Next:** Search. Write `scripts/search.py`: embed a question with the same model,
  compute the dot product against all 1,871 vectors (they're normalized, so dot product
  *is* cosine similarity), and return the top-k chunk_ids sorted by score. Print the
  matched chunk text and doc_id so results are eyeball-able, not just numbers. Try 5-10
  real questions about React and see whether the top hit is actually relevant — this is
  the first moment the system does something recognizable as "search."
