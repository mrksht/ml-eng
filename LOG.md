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

---

## 2026-07-24 — Session 5

- **Did:** Wrote `scripts/search.py`. Embeds the query with the same model as `embed.py`
  (has to be the same model — two different embedding models don't share a number space),
  scores all 1,871 chunks with one `vectors @ query_vector` matrix-vector multiply, sorts,
  prints top-k with doc_id and a text preview so results are eyeball-able, not just scores.
  Ran three real questions:
  - **"how do I memoize an expensive calculation"** → top hit `useMemo` (score 0.494).
    Exactly right.
  - **"what is a ref"** → top hit `learn/referencing-values-with-refs` (score 0.513).
    Exactly right, and #2/#3 (eslint ref rule, useImperativeHandle) are legitimately
    related too.
  - **"how do I center a div with flexbox"** → all 5 top hits were `ViewTransition` docs.
    **Wrong** — there's no CSS layout guide in this corpus, so there's no correct answer
    to retrieve, but the system doesn't know that. It matched on raw CSS text
    (`display: flex`, `align-items: center`) that happens to appear in an unrelated
    animation-API page, and returned it with a normal-looking score. Nothing in the
    output distinguishes this from a real answer.
- **Broke:** Nothing crashed, but Q3 is the important finding: **the system has no way
  to say "I don't know."** It always returns something, and a wrong answer looks exactly
  as confident as a right one when you're just reading text. This is *the* concrete case
  for why Phase 1 needs a labeled eval set instead of trusting eyeballed results — reading
  these three outputs cold, all three look plausible. Only knowing the right answer in
  advance caught #3. At any real scale you can't eyeball your way to knowing what's broken.
- **Next:** Build the labeled eval set (Phase 1, weeks 3-4 of the plan). Write 60-100
  question/answer pairs by hand in a JSONL file — for each, the question, the ideal
  answer, and which doc_id(s) should have been retrieved. Include some deliberately
  unanswerable questions like today's flexbox one, so the eval set can measure whether
  the system (eventually) knows to say "not in this corpus" instead of confidently
  guessing. Put this file somewhere NOT gitignored — probably `eval/qa.jsonl` — since
  it's hand-written and the single most valuable, least regenerable artifact in the repo.

---

## 2026-08-05 — Session 6 (scaffolding, list itself still to come)

- **Did:** Between sessions, spot-checked `search.py` with "how do I use useEffect"
  (top hit `useEffect`, score 0.6415 — best score seen so far). Then set up the eval
  set infrastructure ahead of actually writing the 60-100 questions:
  - `eval/README.md` — schema (`question`, `answer`, `doc_ids`, `answerable`) and rules
    (grade from memory only, ~10-15% should be unanswerable negatives).
  - `eval/qa.jsonl` — seeded with 4 real rows, not placeholders: the useMemo, ref, and
    useEffect queries already verified correct in sessions 5-6, plus the flexbox
    query already verified as a correct-to-reject negative. These count toward the
    60-100, not thrown away.
  - `scripts/validate_eval.py` — checks schema types, flags duplicate questions
    (case/whitespace-insensitive), and confirms every `doc_id` referenced actually
    exists in `corpus/text/react.manifest.jsonl`. Deliberately tested against bad
    input (wrong type, nonexistent doc_id, near-duplicate question) before trusting
    it — all three caught correctly, non-zero exit on failure.
  - Confirmed `eval/` is NOT in `.gitignore` — everything else under active development
    is regenerable and ignored; this is the one artifact that has to be committed.
- **Broke:** Nothing. This was infrastructure, not the actual eval-writing work.
- **Next:** Actually write the questions. Run `python3 scripts/validate_eval.py eval/qa.jsonl`
  after every batch, not just at the end — catching a typo'd doc_id on question 12 is
  cheap; catching it on question 90 means re-checking everything written since. Budget
  several sessions for this, not one. No shortcuts here — this is the file the whole
  measurement layer depends on.

---

## 2026-08-05 — Session 7

- **Did:** Wrote the remaining eval questions across three batches (19 → 33 → 48 → 62),
  validating after each with `scripts/validate_eval.py` rather than waiting until the end.
  **62 questions total, 53 answerable / 9 unanswerable (15%), clears the 60-question floor.**
  Early negatives (Node/Express, PostgreSQL) had zero vocabulary overlap with the corpus —
  easy mode, wouldn't actually stress-test retrieval. Checked this directly: grepped the
  corpus for terms from later negatives (`addEventListener`, `localStorage`,
  `IntersectionObserver`, `async function`, `try {`) and confirmed real overlap (1-36
  files each), so those negatives are genuine traps like the original flexbox case, not
  just off-topic questions. Spot-checked several new questions against `search.py`:
  most retrieve their target doc cleanly, but conceptual questions with no API name to
  anchor on ("does re-render rebuild the whole DOM" -> `render-and-commit`) score close
  to competing docs (0.688 vs 0.697 for the wrong top hit) — a real near-miss, kept as-is
  since that's exactly the kind of case recall@k is meant to catch, not something to fix
  by rewording the question to be easier.
- **Broke:** Nothing broke; this was straight writing + validation, no code changes.
- **Next:** Phase 1, week 5 — the scoring harness itself. Write `scripts/eval.py`: for
  every row in `eval/qa.jsonl`, run `search.py`'s retrieval logic, check whether the
  labeled `doc_ids` appear in the top-k results (recall@k), and for unanswerable rows,
  check whether the system's top score is low enough to distinguish "no good match"
  from a real hit (may need a score threshold — this is itself worth treating as a
  measured decision, not a guess). Print one scorecard: recall@5, recall@1, and how
  many unanswerable questions got a suspiciously confident top score. This is the
  moment "looks right" becomes an actual number.

---

## 2026-08-12 — Session 8

- **Did:** Built `scripts/eval.py` incrementally, verifying each piece before adding
  the next: CLI skeleton -> load eval set -> load the retrieval index (reused
  `search.py`'s vectors/ids/chunks loading pattern) -> batch-embed all 62 questions
  at once (`(62, 384)`) -> score every question against every chunk in a single
  matmul (`query_vectors @ vectors.T` -> `(62, 1871)`) -> loop, compute recall@1 and
  recall@5, and separately track top-scores for answerable vs. unanswerable questions.
  Hit a `ModuleNotFoundError: No module named 'numpy'` from forgetting to activate
  `.venv` in a fresh terminal — confirmed via `which python3` that it was silently
  running system Python instead. Recorded the baseline in `EXPERIMENTS.md` (row 1).
  **First real numbers: recall@1 = 0.547 (29/53), recall@5 = 0.906 (48/53).**
- **Broke:** Nothing crashed, but the confidence-threshold idea from the plan doesn't
  work. Unanswerable questions' top scores go as high as 0.729, while answerable
  (correct) questions can score as low as 0.430 — the two distributions overlap
  heavily, with unanswerable's max exceeding answerable's *mean* (0.601). There is no
  score cutoff that catches bad answers without also rejecting good ones: at the
  midpoint threshold, 1/9 unanswerable questions still slip through while 16/53
  correct answers get wrongly flagged as "no match." **A raw similarity score cannot,
  by itself, distinguish "found it" from "confidently guessed."** Logged as a finding,
  not fixed — the actual fix (score margin between #1 and #2, or an LLM-judge pass)
  is deferred rather than bolted on reflexively.
  Also flagged for later, not investigated now: `useCallback` and `passing-props-to-a-component`
  missed entirely out of top-5 despite being direct, well-named API docs — worth a
  closer look in Phase 3, possibly a chunking issue rather than an embedding one.
- **Next:** Week 6 — wire in actual generation. Take the top-k retrieved chunks for a
  question, build a prompt (question + chunk texts), call an LLM, get a real answer
  back. This is the first end-to-end "ask a question, get prose back" moment — everything
  before this was retrieval only. Decide API vs. local LLM at the start of that session.
  After that: an LLM-judge pass (week 6 of the plan) to score answer quality against
  the eval set's labeled answers, and start on the confidence-signal problem this
  session surfaced.
