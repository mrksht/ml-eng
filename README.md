# ml-eng

A question-answering system over the JavaScript ecosystem's documentation — React, TypeScript, Node, and MDN — built as the spine of a 9-month applied-LLM engineering curriculum.

**Status: week 1 of 40.** Right now this is an ingest script and ten text files. The interesting part hasn't been built yet.

---

## What this is actually about

The system itself is not the point. Plenty of people have built a documentation chatbot. The point is the **measurement layer**: a hand-labeled eval set, a harness that scores retrieval and generation separately, and a running log of experiments where every change to the system has a number attached to it.

The intended end state is a repo whose README reads like an engineering report — baseline, methodology, experiments that worked, experiments that didn't, cost and latency curves — rather than a demo.

## Why this corpus

React + TypeScript + Node + MDN JavaScript, roughly 1,700 documents.

Chosen for two reasons. First, I know this material well enough to grade answers from memory, which is what makes hand-labeling an eval set tractable at a few hours a week. Second, the four sources share vocabulary with genuinely different meanings — `type` in the TypeScript handbook versus `type` on a React prop, `ref`, `module`, `async` — so naive embedding search should confuse them. Predictable failure modes are the useful kind.

## Layout

| Path | What's in it |
|---|---|
| `docs/plans/` | The 9-month curriculum this repo is executing |
| `scripts/` | Ingest and, later, indexing / eval tooling |
| `corpus/` | Source docs (gitignored — regenerable via `scripts/`) |
| `LOG.md` | Per-session log: what I did, what broke, what's next |
| `EXPERIMENTS.md` | Every change with its measured effect. Failures included. |

`LOG.md` and `EXPERIMENTS.md` are the two files worth reading. They're the record of how this was actually built, including the parts that didn't work.

## Roadmap

| Phase | Weeks | What lands |
|---|---|---|
| 1 | 1–6 | Naive baseline + hand-labeled eval set + scoring harness |
| 2 | 7–13 | Fundamentals from scratch — autodiff, BPE, a small transformer |
| 3 | 14–22 | Systematic improvement: chunking, hybrid search, reranking, fine-tuning |
| 4 | 23–32 | Agent loop, trajectory evals, tracing, deployment |
| 5 | 33–40 | Write-up and a second, contrasting project |

Full detail in [`docs/plans/`](docs/plans/).

## Running the ingest

```bash
git clone --depth 1 --filter=blob:none --sparse \
  https://github.com/reactjs/react.dev.git corpus/raw/react.dev
git -C corpus/raw/react.dev sparse-checkout set src/content

python3 scripts/ingest.py react corpus/raw/react.dev/src/content --limit 10
```

The extractor is deliberately naive — it strips frontmatter and nothing else, so MDX components like `<Sandpack>` still leak into the text. That's known and left in place on purpose: the week-2 baseline exists to be beaten, and cleaning it up later is worth an actual measured delta rather than an assumption.
