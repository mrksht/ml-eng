# Eval set

`qa.jsonl` is the single most valuable, least regenerable file in this repo. Everything
else can be rebuilt by re-running a script (see `corpus/` and `.gitignore`). This can't —
it's hand-written, and it's what turns "this looks right" into a real number.

## Schema

One JSON object per line:

```json
{"question": "...", "answer": "...", "doc_ids": ["react/reference/react/useMemo"], "answerable": true}
```

| Field | Type | Meaning |
|---|---|---|
| `question` | string | Something you'd genuinely ask |
| `answer` | string | The correct answer, in your own words, from memory — no looking it up |
| `doc_ids` | list of strings | Which document(s) *should* be retrieved to answer it. Must match `doc_id` values in `corpus/text/react.manifest.jsonl` exactly. Empty list if `answerable` is `false`. |
| `answerable` | bool | `false` for questions this corpus genuinely cannot answer — needed to measure whether the system knows to say "not covered" instead of confidently guessing |

## Rules

- **Grade from memory only.** If you have to go look something up to write the answer, the question isn't ready to be in this set.
- **Include real negatives.** Aim for ~10-15% of the set to be `answerable: false` — questions outside this corpus's scope (React docs only, no general JS/CSS/tooling questions unless they're actually documented here).
- **One doc_id is fine, multiple is fine.** Some questions genuinely need two docs to answer fully — list all of them.
- **Target: 60-100 questions.** Write them over as many sessions as it takes. This is not a script; there's no way to speed it up without weakening it.

## Validating as you go

```bash
python3 scripts/validate_eval.py eval/qa.jsonl
```

Checks schema, catches duplicate questions, and confirms every `doc_id` you reference
actually exists in the manifest — run it after every batch, not just at the end.
