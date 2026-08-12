"""Score retrieval against the hand-labeled eval set.

Usage:
    python3 scripts/eval.py eval/qa.jsonl corpus/embeddings/react
"""

import argparse
import json
import pathlib

import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"  # must match the model used in embed.py


def load_index(vectors_path: pathlib.Path, ids_path: pathlib.Path, chunks_path: pathlib.Path) -> tuple[np.ndarray, list[dict], dict]:
    vectors = np.load(vectors_path)
    ids = [json.loads(line) for line in ids_path.open("r", encoding="utf-8")]
    assert vectors.shape[0] == len(ids), "vector/id count mismatch -- lockstep broken"

    chunk_text = {}
    with chunks_path.open("r", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            chunk_text[row["chunk_id"]] = row["text"]

    return vectors, ids, chunk_text


def load_eval_set(eval_set_path: pathlib.Path) -> list[dict]:
    eval_set = []
    with eval_set_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                row = json.loads(line)
                eval_set.append(row)
    return eval_set


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("eval_set", type=pathlib.Path, help="hand-labeled eval set")
    parser.add_argument("embeddings_prefix", type=pathlib.Path,
                         help="prefix used in embed.py, e.g. corpus/embeddings/react")
    parser.add_argument("--chunks", type=pathlib.Path, default=pathlib.Path("corpus/chunks/react.jsonl"))
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()

    vectors_path = args.embeddings_prefix.with_suffix(".npy")
    ids_path = pathlib.Path(str(args.embeddings_prefix) + ".ids.jsonl")

    eval_set = load_eval_set(args.eval_set)
    vectors, ids, chunk_text = load_index(vectors_path, ids_path, args.chunks)

    model = SentenceTransformer(MODEL_NAME)
    questions = [row["question"] for row in eval_set]
    query_vectors = model.encode(questions, convert_to_numpy=True)

    # every question's similarity score against every chunk, in one matmul
    all_scores = query_vectors @ vectors.T  # (num_questions, num_chunks)

    hits_at_1 = 0
    hits_at_5 = 0
    num_answerable = 0
    answerable_top_scores = []
    unanswerable_top_scores = []
    misses = []  # for eyeballing what went wrong

    for i, row in enumerate(eval_set):
        scores = all_scores[i]
        top_indices = np.argsort(-scores)[: args.top_k]
        retrieved_doc_ids = [ids[idx]["doc_id"] for idx in top_indices]
        top_score = scores[top_indices[0]]

        if row["answerable"]:
            num_answerable += 1
            answerable_top_scores.append(top_score)
            labeled = set(row["doc_ids"])

            hit5 = bool(labeled & set(retrieved_doc_ids))
            hit1 = retrieved_doc_ids[0] in labeled

            if hit1:
                hits_at_1 += 1
            if hit5:
                hits_at_5 += 1
            else:
                misses.append((row["question"], row["doc_ids"], retrieved_doc_ids[:3]))
        else:
            unanswerable_top_scores.append(top_score)

    recall_at_1 = hits_at_1 / num_answerable
    recall_at_5 = hits_at_5 / num_answerable

    print("=== Retrieval scorecard ===")
    print(f"answerable questions:   {num_answerable}")
    print(f"unanswerable questions: {len(unanswerable_top_scores)}")
    print(f"recall@1: {recall_at_1:.3f}  ({hits_at_1}/{num_answerable})")
    print(f"recall@5: {recall_at_5:.3f}  ({hits_at_5}/{num_answerable})")

    print("\n=== Top-score distribution (for picking a confidence threshold) ===")
    ans = np.array(answerable_top_scores)
    unans = np.array(unanswerable_top_scores)
    print(f"answerable   -- min={ans.min():.3f}  mean={ans.mean():.3f}  max={ans.max():.3f}")
    print(f"unanswerable -- min={unans.min():.3f}  mean={unans.mean():.3f}  max={unans.max():.3f}")

    # A naive candidate threshold: the midpoint between the two distributions.
    # If they overlap, that's a real finding, not a bug -- it means top score
    # alone can't cleanly separate "found it" from "confidently made it up".
    threshold = (unans.mean() + ans.mean()) / 2
    would_flag = int((unans >= threshold).sum())
    false_flags = int((ans < threshold).sum())
    print(f"\ncandidate threshold (midpoint of means): {threshold:.3f}")
    print(f"  unanswerable that WOULDN'T be flagged (false confident): {len(unans) - (unans < threshold).sum()}/{len(unans)}")
    print(f"  answerable that WOULD be wrongly flagged as no-match:    {false_flags}/{num_answerable}")

    if misses:
        print(f"\n=== {len(misses)} answerable misses (labeled doc not in top-{args.top_k}) ===")
        for question, labeled, retrieved in misses:
            print(f"  Q: {question}")
            print(f"     labeled:   {labeled}")
            print(f"     retrieved: {retrieved}")


if __name__ == "__main__":
    main()
