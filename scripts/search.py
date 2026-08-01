"""Embed a question and find the most similar chunks by cosine similarity.

Vectors from scripts/embed.py are pre-normalized (norm 1.0), so cosine
similarity is a plain dot product -- no separate normalization step
needed here, just one matrix-vector multiply against all chunks at once.

Usage:
    python3 scripts/search.py corpus/embeddings/react "how do I memoize a value"
"""

import argparse
import json
import pathlib

import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"  # must match the model used in embed.py


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("embeddings_prefix", type=pathlib.Path,
                         help="prefix used in embed.py, e.g. corpus/embeddings/react")
    parser.add_argument("query", help="the question to search for")
    parser.add_argument("--chunks", type=pathlib.Path, default=pathlib.Path("corpus/chunks/react.jsonl"))
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--model", default=MODEL_NAME)
    args = parser.parse_args()

    vectors_path = args.embeddings_prefix.with_suffix(".npy")
    ids_path = pathlib.Path(str(args.embeddings_prefix) + ".ids.jsonl")

    vectors = np.load(vectors_path)
    ids = [json.loads(line) for line in ids_path.open("r", encoding="utf-8")]
    assert vectors.shape[0] == len(ids), "vector/id count mismatch -- lockstep broken"

    chunk_text = {}
    with args.chunks.open("r", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            chunk_text[row["chunk_id"]] = row["text"]

    model = SentenceTransformer(args.model)
    query_vector = model.encode([args.query], convert_to_numpy=True)[0]

    scores = vectors @ query_vector  # (1871,) -- one dot product per chunk, all at once
    top_indices = np.argsort(-scores)[: args.top_k]

    print(f"query: {args.query!r}\n")
    for rank, i in enumerate(top_indices, start=1):
        chunk_id = ids[i]["chunk_id"]
        doc_id = ids[i]["doc_id"]
        score = scores[i]
        text = chunk_text[chunk_id]
        preview = text[:300].replace("\n", " ")
        print(f"#{rank}  score={score:.4f}  doc={doc_id}")
        print(f"      {preview}...")
        print()


if __name__ == "__main__":
    main()
