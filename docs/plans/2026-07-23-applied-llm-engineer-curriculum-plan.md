# Applied LLM Engineer — 9-Month Curriculum

Created: 2026-07-23

---

## The Frame

**Target role:** Applied / LLM product ML engineer — someone who ships ML-powered features (retrieval, agents, evals, fine-tuning) inside a product team.

**Starting point:** Strong working developer. Comfortable shipping code. Has done tutorials and API calls. Cannot yet write a training loop from scratch or explain backprop.

**Budget:** ~1 hour per day or every 2 days ≈ **3.5 hrs/week ≈ 140 hours over 40 weeks.**

That number is the single most important constraint in this document. For reference, a full-time ML bootcamp is 400–600 hours. You have roughly a quarter of that. This plan is therefore built around **aggressive subtraction** — most of what a general "become an ML engineer" curriculum contains has been deliberately cut, and the cuts are listed explicitly below so you can disagree with them on purpose rather than by accident.

### What this plan bets on

Most applied-LLM portfolios look identical: someone built a RAG chatbot, it demos nicely, and there is no evidence it works. The scarce skill in this market is not building the thing — it's **measuring** the thing. Eval harnesses, labeled datasets, ablation studies, cost/latency curves.

So the bet is: **one product, built continuously, with a rigorous measurement layer wrapped around it from week 5 onward.** Every improvement you make gets a number attached. At the end you have a repo whose README reads like an engineering report, not a demo.

That artifact is worth more in an interview than three separate tutorial projects.

---

## Non-Goals (What This Plan Deliberately Cuts)

These are real ML skills. They are cut because they do not pay for themselves inside 140 hours *for this specific target role*. If your target shifts, revisit this list first.

| Cut | Why |
|---|---|
| Classical ML depth (sklearn, XGBoost, feature engineering) | Rarely the job in LLM product roles. You get a shallow pass in Phase 5 only. |
| Kaggle competitions | Optimizes leaderboard skills, not shipping skills. Poor hours-to-hireability ratio here. |
| Deep math (optimization theory, measure-theoretic probability) | You need intuition, not proofs. Phase 2 buys the intuition far more cheaply. |
| Distributed / multi-GPU training | You cannot practice it without hardware, and applied roles rarely require it. |
| Computer vision, RL | Different job families. Zero overlap with your target. |
| Breadth-first course completion (full fast.ai, full CS231n) | Courses die at 3.5 hrs/week — you lose more to context-reload than you gain per session. Theory is pulled in on demand instead. |
| MLOps certification tracks (Kubeflow, SageMaker, etc.) | Vendor-specific, fast-rotating, and learnable on the job in a week. |

**One deliberate inclusion that looks like a violation of the above:** Phase 2 spends ~25 hours implementing a transformer from scratch, which you will never do at work. It stays because it is the single cheapest conversion of "I call APIs" into "I understand what's inside," and it is the thing interviewers probe to separate the two. It is credibility infrastructure, not job training.

---

## The Spine Project

**One project, built continuously across all 9 months.** You never start from a blank page; every session extends something that already runs.

### Choosing your corpus (do this in Session 1, do not overthink it)

The spine is a **question-answering system over a document corpus you personally care about**, which then grows into an agent. The corpus matters more than you'd think — you will be staring at it for 9 months, and motivation decay is the #1 failure mode of this plan.

Good corpus properties:
- You genuinely want answers from it (not a toy dataset)
- 100–5,000 documents (small enough to iterate, large enough that retrieval is non-trivial)
- You are enough of a domain expert to *label answers as right or wrong without looking things up* — this is non-negotiable, because Phase 1 requires you to hand-label an eval set

Candidate directions: your own domain's technical docs; a hobby you have real depth in; your reading archive; a public corpus in a field you know well. Something you have real opinions about beats something impressive-sounding.

**Anti-requirement:** do not pick "all of Wikipedia" or a generic public benchmark. You lose the ability to judge correctness, which kills Phase 1.

### Why this shape

It is the only project shape that naturally demands, in dependency order: embeddings → retrieval → evaluation → data labeling → fine-tuning → tool use → agent loops → production concerns. You do not have to contrive reasons to learn each thing; the project breaks and the next topic is the fix.

---

## Session Protocol

This is the operational core of the plan. At 3.5 hrs/week, **context reload is your biggest tax.** These rules exist to make it near-zero.

1. **Every session ends with a commit.** Even a broken one, on a branch. No exceptions.
2. **Every session ends with 3 lines appended to `LOG.md`:**
   - What I did
   - What broke / what I don't understand yet
   - The exact next action (specific enough to start cold)
3. **Every session starts by reading the last `LOG.md` entry.** Budget 5 minutes, not 20.
4. **Never end a session mid-refactor.** If you're 15 minutes from the end and mid-surgery, either finish small or `git stash` and write the log honestly.
5. **Long-running work goes to background.** Training runs, embedding jobs, and eval sweeps get kicked off at session start (Colab, a background process) and inspected next session. Never sit and watch a progress bar with your one hour.
6. **No tutorial without an immediate application.** If you watch a video, the same session must apply it to the spine. Passive consumption is the failure mode that feels like progress.
7. **One session per week is allowed to be "read-only"** — a paper, a blog post, no code. More than one and you're drifting.

### The weekly rhythm

| Cadence | Sessions/week | What that buys |
|---|---|---|
| Daily 1hr | ~5–7 | Ahead of schedule; use slack for depth, not more scope |
| Every 2 days | ~3–4 | **The plan is calibrated to this.** 40 weeks as written. |
| Below 3/week | ≤2 | Below the viability floor — see Risks |

---

## Phase Map

| Phase | Weeks | Hours | Theme | Exit artifact |
|---|---|---|---|---|
| 1 | 1–6 | ~21 | Baseline + measurement first | `make eval` prints a scorecard |
| 2 | 7–13 | ~25 | Fundamentals from scratch | A transformer you wrote, trained |
| 3 | 14–22 | ~30 | Make the number go up | Ablation table, ~10 experiments |
| 4 | 23–32 | ~35 | Agentic + production | Deployed, traced, cost-budgeted |
| 5 | 33–40 | ~25 | Evidence + breadth | Write-up, 2nd project, interview-ready |

**Total: ~136 hours across 40 weeks.** Add a 20% buffer for life and this is realistically **44–48 weeks** — comfortably inside your 6–12 month window, with the employable-artifact threshold crossed much earlier (end of Phase 3, ~week 22).

---

## Phase 1 — Baseline and Measurement First (Weeks 1–6, ~21h)

**The pedagogical inversion:** you build the eval harness *before* you optimize anything. Almost everyone does this backwards — they tune for months on vibes, then discover they can't tell if they improved. Doing it in this order is also the exact habit that makes you employable.

**Weeks 1–2 — Get something end-to-end working, deliberately naively**
- Pick the corpus. Ingest and normalize to plain text.
- Fixed-size chunking. No cleverness — you want a bad baseline you can beat later.
- Embed chunks with a hosted embedding API or `sentence-transformers` locally.
- **Store vectors in a numpy array and do cosine similarity by hand.** No vector DB yet. You need to see that retrieval is just a dot product before a library hides it from you.
- Wire retrieval → prompt → generation. Get one real answer out.

**Weeks 3–4 — Build the labeled eval set (the unglamorous, highest-value work)**
- Hand-write **60–100 question/answer pairs** against your corpus. Yes, by hand. This is the skill nobody has.
- For each: the question, the ideal answer, and **which chunk(s) should have been retrieved.** That second field is what lets you measure retrieval separately from generation.
- Include deliberately hard cases: multi-hop questions, questions your corpus *cannot* answer (the system should say so), ambiguous phrasings, near-duplicate topics.
- Store as JSONL, version it in git.

**Week 5 — The harness**
- Retrieval metrics: recall@k, MRR. Compute them against your labeled chunk IDs.
- A single command that runs the whole set and prints a scorecard.
- Log every run's results to a file with a timestamp and a git SHA. You are building a lab notebook.

**Week 6 — LLM-as-judge, and calibrating it**
- Add an LLM judge for answer quality against your ideal answers.
- **Then check the judge against yourself:** hand-grade 25 outputs, compare to the judge's grades, measure agreement. Tune the judge prompt until agreement is high.
- Understanding that *your judge is itself a model that needs evaluating* is a genuinely senior insight, and it comes up in interviews.

**Phase 1 exit criteria**
- [ ] One command produces a scorecard: recall@k, MRR, judge score, cost, p50/p95 latency
- [ ] ≥60 labeled examples in version control
- [ ] Judge agreement with your own grading measured and written down
- [ ] `LOG.md` has an entry for every session so far

---

## Phase 2 — Fundamentals From Scratch (Weeks 7–13, ~25h)

**Why here and not week 1:** you have now spent six weeks using embeddings and generation, and you have hit real confusion — why does this chunk retrieve, why does the model ignore context, why does token count explode. Learning the internals now lands on prepared ground. Starting here instead would have been abstract, and abstract loses at 3.5 hrs/week.

**Primary resource:** Karpathy's *Neural Networks: Zero to Hero*. It is free, it is the best thing available for this, and it is exactly calibrated to a strong developer who lacks ML internals. Supplement with Raschka's *Build a Large Language Model (From Scratch)* if you want a book-shaped path.

| Weeks | Topic | Sessions | Tie-back to the spine |
|---|---|---|---|
| 7 | Backprop from scratch (micrograd) | 2–3 | — pure fundamentals |
| 8 | Tokenization / BPE | 2 | Directly explains your chunking and token-count bugs |
| 9–10 | Bigram → MLP language model | 3–4 | Sampling, loss curves, overfitting seen firsthand |
| 11–12 | Attention + minimal transformer | 4–5 | You now know what your API call is doing |
| 13 | Embeddings + contrastive loss | 2 | Sets up the Phase 3 embedder fine-tune |

**Practicalities**
- Train on Colab (free tier is fine at this scale) or local MPS on your Mac. Nothing here needs a serious GPU.
- Kick training runs off at session start, inspect next session (Protocol rule 5).
- **Do not just watch the videos.** Type the code. Break it on purpose. The exercises at the end of each video are the actual learning.

**Phase 2 exit criteria**
- [ ] A working micrograd-style autodiff engine you wrote
- [ ] A BPE tokenizer you wrote
- [ ] A small transformer, trained by you, that generates plausible text
- [ ] You can explain, at a whiteboard, what Q/K/V do and why attention scales with sequence length squared
- [ ] One concrete fix applied to the spine project using something you learned here

**Motivation warning:** weeks 9–12 are the hardest stretch in this plan and the least immediately rewarding — the spine project barely moves. This is the most likely place to quit. Mitigation is in the Risks table; read it before you get there, not during.

---

## Phase 3 — Make the Number Go Up (Weeks 14–22, ~30h)

Now the harness from Phase 1 gets used in anger. **Each item below is an experiment: hypothesis, change, measurement, keep-or-revert, logged.** This phase is the portfolio.

Maintain a `EXPERIMENTS.md` results table from day one of this phase: experiment, hypothesis, delta on recall@k, delta on judge score, delta on cost, delta on latency, verdict.

| Weeks | Experiment | What you learn |
|---|---|---|
| 14 | Chunking ablation (size, overlap, semantic vs fixed, structural) | That chunking often matters more than model choice |
| 15 | Hybrid search: BM25 + dense, fusion weighting | Lexical still beats embeddings on rare terms and IDs |
| 16 | Cross-encoder reranking | Two-stage retrieval; precision/latency tradeoff |
| 17 | Query rewriting / HyDE / multi-query | Query-side vs document-side improvement |
| 18 | Prompt variants as measured experiments | Prompting is empirical, not aesthetic |
| 19–20 | **Fine-tune an embedder or reranker (LoRA/PEFT) on your labeled data** | *When* to fine-tune vs prompt vs retrieve — the highest-value judgment call in this job |
| 21 | Structured outputs + function calling | Reliability of constrained generation |
| 22 | Consolidation: swap in a vector DB, clean up, re-baseline | Now the library is a convenience, not a mystery |

**On the fine-tuning week specifically:** the point is not that fine-tuning wins. It may well lose to a better reranker at a fraction of the cost — and *measuring that and writing it down* is a better portfolio result than a successful fine-tune. Report what happened, not what you hoped.

**Phase 3 exit criteria**
- [ ] ≥10 logged experiments with before/after numbers
- [ ] Measurable, defensible improvement over the Week 2 baseline
- [ ] At least one experiment that **failed**, documented with your analysis of why
- [ ] You can articulate the RAG vs fine-tune vs prompt tradeoff with numbers *from your own project*

**You are employable-ish from here.** Everything after this widens the range of roles and raises the level you enter at.

---

## Phase 4 — Agentic and Production (Weeks 23–32, ~35h)

| Weeks | Work |
|---|---|
| 23–24 | Convert to a tool-using agent: retrieval becomes one tool among several; add 2–3 more (search, calculation, a write action) |
| 25–26 | **Agent evals** — score the trajectory, not just the final answer. Did it pick the right tool? Recover from a bad call? Terminate? |
| 27 | Failure handling: retries, timeouts, fallback models, graceful degradation |
| 28 | Guardrails: refusals, injection resistance, output validation |
| 29 | Observability: tracing every step, token and cost accounting, latency budgets |
| 30 | Optimization pass: caching, streaming, batching, smaller-model routing — all measured |
| 31 | **Deploy it.** Real URL, real auth, real logging. |
| 32 | Get 5 real users. Watch them break it. Fix what they broke. |

**Weeks 25–26 are the differentiator.** Agent trajectory evaluation is genuinely hard and genuinely rare. Most candidates have never thought about how to test a multi-step loop. If you can talk about this fluently you will be in a small minority.

**Week 32 matters more than it looks.** "I put it in front of five people and here is what surprised me" is a product-sense signal, and applied ML roles screen for it.

**Phase 4 exit criteria**
- [ ] Deployed, publicly reachable, doesn't fall over
- [ ] Every request traced with token cost and latency
- [ ] An agent eval suite that scores trajectories
- [ ] A documented cost/latency optimization with before/after numbers
- [ ] Feedback from ≥5 real users, and at least one fix driven by it

---

## Phase 5 — Evidence and Breadth (Weeks 33–40, ~25h)

You have the skills. This phase converts them into things a hiring process can actually see.

**Weeks 33–34 — The write-up**
- A technical post structured as an engineering report: problem, baseline, eval methodology, experiments, what failed, what shipped, cost/latency, what you'd do next.
- Lead with the eval methodology, not the architecture diagram. That ordering is itself a signal.
- Rewrite the repo README to the same standard. Most hiring managers read the README and nothing else.

**Weeks 35–37 — Second project, deliberately contrasting (~10h, kept small)**
Pick something that is *not* RAG, to show you aren't a one-trick candidate. Strong options:
- A fine-tuned small model for a narrow classification/extraction task, with a proper train/val/test split — this is also where your one pass at classical ML evaluation habits lands
- A structured-extraction pipeline over messy real documents, with an accuracy target
- An eval harness for someone *else's* open-source LLM project

Timebox this hard. It is a supporting exhibit, not a second spine.

**Weeks 38–39 — Interview readiness**
- Whiteboard drills: attention, tokenization, embeddings, why RAG over fine-tuning, how you'd eval X
- Rehearse your project narrative in 3 lengths: 30 seconds, 3 minutes, 30 minutes
- Prepare your "here's an experiment that failed and what I learned" story — it gets asked constantly and most candidates have nothing

**Week 40 — Visibility**
- One meaningful open-source contribution to an LLM tooling repo (an eval integration, a doc fix with real substance, a bug fix). Small is fine; real is what matters.
- Make the work findable: post the write-up, put the repo somewhere people look.

**Phase 5 exit criteria**
- [ ] Published technical write-up
- [ ] Two projects, one deep and one contrasting
- [ ] Can explain any of your own architectural choices under pushback
- [ ] One merged open-source contribution

---

## Resources (Prioritized, Not Exhaustive)

**Use in this order. Do not accumulate more.** Resource hoarding is procrastination that feels like diligence.

| Tier | Resource | When |
|---|---|---|
| Core | Karpathy, *Neural Networks: Zero to Hero* | Phase 2, entirely |
| Core | Chip Huyen, *AI Engineering* | Skim now, reread Phase 3–4 |
| Core | Hamel Husain's and Eugene Yan's writing on LLM evals | Phase 1 and Phase 4 |
| Reference | HuggingFace docs — `transformers`, `sentence-transformers`, `peft` | On demand |
| Reference | Raschka, *Build an LLM (From Scratch)* | Phase 2, if you prefer books to video |
| Reference | *Attention Is All You Need* + Alammar's *Illustrated Transformer* | Week 11 |
| Tooling | A tracing/eval platform (Langfuse, Braintrust, W&B or similar) | Phase 4 only — after you've built your own harness first |

**Deliberate sequencing note:** build your own eval harness in Phase 1 before touching any eval framework. If you adopt a framework first, you learn its API instead of the concepts, and you will not be able to reason about evals in an interview.

**Budget:** roughly **$20–60/month** — API calls for generation and judging, plus Colab Pro during Phase 2 if free-tier limits annoy you. Keep a running cost log; it doubles as Phase 4 material.

**Freshness caveat:** the tooling rows above reflect my knowledge as of early 2026. The conceptual spine of this plan is stable, but specific model choices, pricing, and library APIs move fast — worth a check before you commit to any of them.

---

## Risks and Mitigations

| Risk | Likelihood | Mitigation |
|---|---|---|
| **Motivation collapse in weeks 9–12** (Phase 2, hardest and least rewarding) | High | Pre-commit: allow yourself to interleave one spine-project session per week during Phase 2 so visible progress never fully stops. Also: Phase 2 is the *only* phase you're permitted to stretch — take 9 weeks instead of 7 rather than quitting. |
| **Tutorial drift** — consuming content instead of building | High | Protocol rule 6. If two consecutive log entries have no commit, you've drifted; force the next session to be code-only. |
| **Scope creep on the spine** — adding features instead of measuring | Medium | Features must be justified by a number on the scorecard. "It would be cool if" is not a justification. |
| **Corpus regret** — realizing in week 8 you picked a boring corpus | Medium | Permission to switch **once**, before week 10, and only once. The harness and code carry over; only the data changes. After week 10, live with it. |
| **Cadence falls below 3 sessions/week** | Medium | Below ~2.5 hrs/week the context-reload tax exceeds the work done and the plan stops functioning. If this persists 3 weeks, don't just fall behind quietly — re-scope: cut Phase 5's second project and Phase 4's optimization week first. |
| **1-hour sessions too short for training runs** | Certain in Phase 2 | Protocol rule 5 — start runs at session open, inspect next session. Never watch a progress bar. |
| **Job market shifts under you** | Low-Medium | The eval/measurement skill is the most durable part of this plan and transfers across whatever the tooling looks like in 2027. It's weighted heavily on purpose. |

---

## Checkpoints

Four honest reviews. Put them in your calendar now.

| When | Question to answer honestly |
|---|---|
| **Week 6** | Does `make eval` actually run and produce numbers you trust? If not, do not proceed to Phase 2 — fix this first. Everything downstream depends on it. |
| **Week 13** | Can you explain attention at a whiteboard without notes? If no, add 2 weeks rather than papering over it. |
| **Week 22** | Do you have ≥10 logged experiments with real deltas? This is the employability checkpoint. If yes, you can start interviewing opportunistically while continuing Phase 4. |
| **Week 32** | Is it deployed and has anyone else used it? If not, stop adding features and ship what exists. |

---

## What To Do In Session 1

1. `git init` in `ml-eng/`. Create `LOG.md` and `EXPERIMENTS.md`.
2. Decide the corpus. Timebox this to 20 minutes — a good-enough corpus you start on today beats a perfect one you pick next week.
3. Write down, in `LOG.md`, why you picked it and what questions you actually want it to answer.
4. Ingest 10 documents. Just 10. Print the text.
5. Commit. Write the three log lines.

That's the hour. The plan starts working the moment you have something committed.
