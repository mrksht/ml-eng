"""Turn a folder of upstream markdown docs into flat plain-text documents.

This is deliberately dumb. The whole point of the week-1 baseline is that it
should be easy to beat later -- no smart parsing, no structural chunking, no
cleanup beyond stripping frontmatter. Phase 3 is where this gets interesting.

Usage:
    python3 scripts/ingest.py react corpus/raw/react.dev/src/content --limit 10
"""

import argparse
import json
import pathlib
import re

FRONTMATTER = re.compile(r"^---\n.*?\n---\n", re.DOTALL)


def extract(path: pathlib.Path) -> tuple[str, str]:
    """Return (title, body) for one markdown file."""
    text = path.read_text(encoding="utf-8", errors="replace")

    title = ""
    match = FRONTMATTER.match(text)
    if match:
        for line in match.group(0).splitlines():
            if line.startswith("title:"):
                title = line[len("title:"):].strip().strip("\"'")
        text = text[match.end():]

    if not title:
        heading = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
        title = heading.group(1).strip() if heading else path.stem

    return title, text.strip()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", help="short name for this source, e.g. 'react'")
    parser.add_argument("root", type=pathlib.Path, help="directory of markdown files")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument(
        "--include",
        nargs="*",
        default=None,
        metavar="DIR",
        help="only ingest files under these top-level subdirectories, e.g. reference learn",
    )
    parser.add_argument("--out", type=pathlib.Path, default=pathlib.Path("corpus/text"))
    args = parser.parse_args()

    files = sorted(p for p in args.root.rglob("*.md") if p.is_file())
    if args.include:
        allowed = set(args.include)
        files = [p for p in files if p.relative_to(args.root).parts[0] in allowed]
    if args.limit:
        files = files[: args.limit]

    out_dir = args.out / args.source
    out_dir.mkdir(parents=True, exist_ok=True)

    manifest = []
    for path in files:
        title, body = extract(path)
        rel = path.relative_to(args.root)
        doc_id = f"{args.source}/{rel.with_suffix('')}"
        dest = out_dir / rel.with_suffix(".txt")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(body, encoding="utf-8")

        manifest.append({
            "doc_id": doc_id,
            "source": args.source,
            "title": title,
            "path": str(dest),
            "chars": len(body),
        })

    manifest_path = args.out / f"{args.source}.manifest.jsonl"
    with manifest_path.open("w", encoding="utf-8") as fh:
        for row in manifest:
            fh.write(json.dumps(row) + "\n")

    total = sum(row["chars"] for row in manifest)
    print(f"{len(manifest)} docs -> {out_dir}")
    print(f"{total:,} chars total, {total // max(len(manifest), 1):,} avg")
    print(f"manifest: {manifest_path}")


if __name__ == "__main__":
    main()
