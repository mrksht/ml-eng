# Experiments

Every change to the system gets a row. No row, no change.

Starts filling up in Phase 3 (week 14), but log anything earlier that moves a number.

Rules:
- **Hypothesis before the change.** Write what you expect to happen, then find out if you were right. Being wrong on the record is the point.
- **One variable at a time.** Two changes at once means you learned nothing.
- **Keep the failures.** A documented failed experiment is worth more in an interview than a successful one, because almost nobody has any.

| # | Date | Experiment | Hypothesis | recall@5 | MRR | Judge | Cost/query | p95 latency | Verdict |
|---|------|-----------|-----------|----------|-----|-------|-----------|-------------|---------|
| 1 | 2026-08-12 | Naive baseline: fixed 2000-char chunks, all-MiniLM-L6-v2, raw cosine, no generation yet | Establish a starting number before any deliberate improvement | 0.906 (48/53) | — (not yet computed) | n/a — no generation step yet | n/a | n/a | **Keep as baseline.** recall@1 = 0.547 (29/53) — best guess wrong nearly half the time even though the right doc is almost always in top-5. Separate finding: top similarity score does NOT reliably separate answerable from unanswerable questions — unanswerable max score (0.729) exceeds answerable mean (0.601); no clean threshold exists. A score-only "I don't know" gate will not work as designed; needs a different signal (e.g. score margin between #1 and #2, or an LLM-judge pass) — deferred, not solved here. |
