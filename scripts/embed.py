"""Embed chunks into vectors for similarity search.

Loads a small local sentence-transformers model (no API key, no cost)
and encodes every chunk's text into a fixed-length vector. Saves the
vectors and their chunk_ids as two parallel arrays that must stay in
lockstep -- row i of the vectors always corresponds to entry i of the
ids, forever. That pairing is the one thing not to get wrong here.

Usage:
    python3 scripts/embed.py corpus/chunks/react.jsonl corpus/embeddings/react
"""

import argparse
import json
import pathlib

import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"  # 384-dim, small, fast on CPU


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("chunks", type=pathlib.Path, help="chunk JSONL file")
    parser.add_argument("out_prefix", type=pathlib.Path,
                         help="writes <out_prefix>.npy and <out_prefix>.ids.jsonl")
    parser.add_argument("--model", default=MODEL_NAME)
    parser.add_argument("--batch-size", type=int, default=64)
    args = parser.parse_args()

    chunk_ids = []
    doc_ids = []
    texts = []
    with args.chunks.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            chunk_ids.append(row["chunk_id"])
            doc_ids.append(row["doc_id"])
            texts.append(row["text"])

    print(f"loaded {len(texts)} chunks")
    print(f"loading model: {args.model}")
    model = SentenceTransformer(args.model)

    vectors = model.encode(
        texts,
        batch_size=args.batch_size,
        show_progress_bar=True,
        convert_to_numpy=True,
    )

    args.out_prefix.parent.mkdir(parents=True, exist_ok=True)
    vectors_path = args.out_prefix.with_suffix(".npy")
    ids_path = pathlib.Path(str(args.out_prefix) + ".ids.jsonl")

    np.save(vectors_path, vectors)
    with ids_path.open("w", encoding="utf-8") as f:
        for chunk_id, doc_id in zip(chunk_ids, doc_ids):
            f.write(json.dumps({"chunk_id": chunk_id, "doc_id": doc_id}) + "\n")

    print(f"vectors: {vectors_path}  shape={vectors.shape}")
    print(f"ids:     {ids_path}  ({len(chunk_ids)} rows)")
    assert vectors.shape[0] == len(chunk_ids), "vector/id count mismatch -- lockstep broken"


if __name__ == "__main__":
    main()
