"""Render untouched checkpoint JSONL records into raw ASR text."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from .io import read_jsonl


def overlap_length(previous: str, current: str, limit: int = 80) -> int:
    """Return the largest exact suffix/prefix overlap, avoiding duplicate joins."""
    for length in range(min(len(previous), len(current), limit), 1, -1):
        if previous[-length:] == current[:length]:
            return length
    return 0


def render_raw_text(rows: list[dict[str, Any]]) -> str:
    """Join recognition output without inserting punctuation or editorial changes."""
    chunks: list[str] = []
    previous_full_text = ""
    for row in sorted(rows, key=lambda item: int(item["id"])):
        text = str(row.get("text", "")).strip()
        if row.get("overlap_from_previous") and previous_full_text:
            text = text[overlap_length(previous_full_text, text) :]
        if text:
            chunks.append(text)
        previous_full_text = str(row.get("text", "")).strip()
    return "\n".join(chunks) + ("\n" if chunks else "")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-jsonl", type=Path, required=True)
    parser.add_argument("--output-txt", type=Path, required=True)
    args = parser.parse_args()
    args.output_txt.parent.mkdir(parents=True, exist_ok=True)
    args.output_txt.write_text(render_raw_text(read_jsonl(args.input_jsonl)), encoding="utf-8")


if __name__ == "__main__":
    main()
