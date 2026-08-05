"""Validate the hand-written eval set against schema and the corpus manifest.

Catches mistakes at write time instead of three weeks from now when the
eval harness silently scores against a typo'd doc_id and nothing looks
wrong. Run this after every batch of questions, not just at the end.

Usage:
    python3 scripts/validate_eval.py eval/qa.jsonl
"""

import argparse
import json
import pathlib
import sys

REQUIRED_KEYS = {"question", "answer", "doc_ids", "answerable"}


def load_manifest_doc_ids(manifest_path: pathlib.Path) -> set[str]:
    doc_ids = set()
    with manifest_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                doc_ids.add(json.loads(line)["doc_id"])
    return doc_ids


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("eval_file", type=pathlib.Path)
    parser.add_argument(
        "--manifest", type=pathlib.Path,
        default=pathlib.Path("corpus/text/react.manifest.jsonl"),
        help="used to confirm every doc_id in the eval set actually exists",
    )
    args = parser.parse_args()

    if not args.manifest.exists():
        print(f"error: manifest not found at {args.manifest}", file=sys.stderr)
        print("run scripts/ingest.py first to regenerate it", file=sys.stderr)
        sys.exit(1)

    valid_doc_ids = load_manifest_doc_ids(args.manifest)

    errors = []
    seen_questions = {}
    answerable_count = 0
    unanswerable_count = 0

    with args.eval_file.open("r", encoding="utf-8") as f:
        for lineno, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue

            try:
                row = json.loads(line)
            except json.JSONDecodeError as e:
                errors.append(f"line {lineno}: invalid JSON -- {e}")
                continue

            missing = REQUIRED_KEYS - row.keys()
            if missing:
                errors.append(f"line {lineno}: missing keys {sorted(missing)}")
                continue

            question = row["question"]
            answer = row["answer"]
            doc_ids = row["doc_ids"]
            answerable = row["answerable"]

            if not isinstance(question, str) or not question.strip():
                errors.append(f"line {lineno}: question must be a non-empty string")
            if not isinstance(answer, str) or not answer.strip():
                errors.append(f"line {lineno}: answer must be a non-empty string")
            if not isinstance(doc_ids, list):
                errors.append(f"line {lineno}: doc_ids must be a list")
                doc_ids = []
            if not isinstance(answerable, bool):
                errors.append(f"line {lineno}: answerable must be true/false, got {answerable!r}")

            if isinstance(question, str):
                key = question.strip().lower()
                if key in seen_questions:
                    errors.append(
                        f"line {lineno}: duplicate question (first seen on line {seen_questions[key]})"
                    )
                else:
                    seen_questions[key] = lineno

            if answerable is True:
                answerable_count += 1
                if not doc_ids:
                    errors.append(f"line {lineno}: answerable=true but doc_ids is empty")
                for doc_id in doc_ids:
                    if doc_id not in valid_doc_ids:
                        errors.append(
                            f"line {lineno}: doc_id {doc_id!r} not found in manifest "
                            f"(typo, or doc was excluded/renamed since this was written)"
                        )
            elif answerable is False:
                unanswerable_count += 1
                if doc_ids:
                    errors.append(f"line {lineno}: answerable=false but doc_ids is non-empty")

    total = answerable_count + unanswerable_count
    print(f"{total} questions  ({answerable_count} answerable, {unanswerable_count} unanswerable)")
    if total:
        pct = 100 * unanswerable_count / total
        print(f"unanswerable share: {pct:.0f}%  (aim for roughly 10-15%)")

    if errors:
        print(f"\n{len(errors)} problem(s):")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)

    print("\nno problems found")


if __name__ == "__main__":
    main()
