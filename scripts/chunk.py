"""Split ingested documents into overlapping fixed-size text chunks.

Deliberately naive: splits on raw characters, no sentence or markdown
awareness. This is the dumb baseline Phase 3 experiments (semantic
chunking, structural chunking) get measured against -- don't improve it
before there's a harness that can prove the improvement.

Usage:
    python3 scripts/chunk.py corpus/text/react.manifest.jsonl corpus/chunks/react.jsonl
"""

import argparse
import json
import pathlib

CHUNK_SIZE = 2000  # characters, not tokens -- see docs/plans for why
OVERLAP = 300  # ~15%, enough that a boundary rarely lands mid-idea


def make_chunks(doc_id: str, title: str, text: str,
                 chunk_size: int = CHUNK_SIZE, overlap: int = OVERLAP) -> list[dict]:
    chunks = []
    start = 0
    i = 0
    while start < len(text):
        end = start + chunk_size
        piece = text[start:end]
        chunks.append({
            "chunk_id": f"{doc_id}#{i}",
            "doc_id": doc_id,
            "title": title,
            "position": i,
            "start_char": start,
            "text": piece,
        })
        if end >= len(text):
            break
        start = end - overlap
        i += 1
    return chunks


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=pathlib.Path)
    parser.add_argument("out", type=pathlib.Path)
    parser.add_argument("--chunk-size", type=int, default=CHUNK_SIZE)
    parser.add_argument("--overlap", type=int, default=OVERLAP)
    args = parser.parse_args()

    args.out.parent.mkdir(parents=True, exist_ok=True)

    doc_count = 0
    chunk_count = 0

    with args.manifest.open("r", encoding="utf-8") as manifest_file, \
         args.out.open("w", encoding="utf-8") as out_file:

        for line in manifest_file:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)

            text = pathlib.Path(row["path"]).read_text(encoding="utf-8")
            chunks = make_chunks(
                row["doc_id"], row["title"], text,
                chunk_size=args.chunk_size, overlap=args.overlap,
            )

            for chunk in chunks:
                out_file.write(json.dumps(chunk) + "\n")

            doc_count += 1
            chunk_count += len(chunks)

    print(f"{doc_count} docs -> {chunk_count} chunks")
    print(f"avg {chunk_count / max(doc_count, 1):.1f} chunks/doc")
    print(f"chunk_size={args.chunk_size} overlap={args.overlap}")
    print(f"out: {args.out}")


if __name__ == "__main__":
    main()
