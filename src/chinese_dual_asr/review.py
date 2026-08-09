"""Create a neutral paired-review manifest; final transcription remains human work."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .io import read_jsonl, write_jsonl


def index_rows(rows: list[dict[str, Any]]) -> dict[int, dict[str, Any]]:
    indexed: dict[int, dict[str, Any]] = {}
    for row in rows:
        identifier = int(row["id"])
        if identifier in indexed:
            raise ValueError(f"Duplicate segment id: {identifier}")
        indexed[identifier] = row
    return indexed


def build_review_rows(
    funasr_rows: list[dict[str, Any]], firered_rows: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Pair independent outputs by segment id without choosing or rewriting text."""
    funasr = index_rows(funasr_rows)
    firered = index_rows(firered_rows)
    all_ids = sorted(set(funasr) | set(firered))
    paired: list[dict[str, Any]] = []
    for identifier in all_ids:
        left, right = funasr.get(identifier), firered.get(identifier)
        source = left or right
        assert source is not None
        paired.append(
            {
                "id": identifier,
                "start": source.get("start"),
                "end": source.get("end"),
                "overlap_from_previous": bool(source.get("overlap_from_previous")),
                "funasr_raw": None if left is None else str(left.get("text", "")),
                "firered_raw": None if right is None else str(right.get("text", "")),
                "editorial_decision": "",
            }
        )
    return paired


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--funasr-jsonl", type=Path, required=True)
    parser.add_argument("--firered-jsonl", type=Path, required=True)
    parser.add_argument("--output-jsonl", type=Path, required=True)
    parser.add_argument("--summary-json", type=Path)
    args = parser.parse_args()
    rows = build_review_rows(read_jsonl(args.funasr_jsonl), read_jsonl(args.firered_jsonl))
    write_jsonl(args.output_jsonl, rows)
    if args.summary_json:
        args.summary_json.parent.mkdir(parents=True, exist_ok=True)
        args.summary_json.write_text(
            json.dumps({"segments": len(rows)}, indent=2) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()
