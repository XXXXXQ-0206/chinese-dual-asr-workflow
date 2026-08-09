"""Checkpointed runner support shared by optional ASR-model adapters."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from .io import read_jsonl, write_jsonl

Recognizer = Callable[[list[dict[str, Any]]], list[dict[str, Any]]]


def run_checkpointed(
    manifest: Path, output_jsonl: Path, batch_size: int, recognize: Recognizer
) -> int:
    """Run only missing segments and atomically rewrite a sorted checkpoint."""
    if batch_size < 1:
        raise ValueError("batch_size must be at least 1")
    requested = read_jsonl(manifest)
    existing = (
        {int(row["id"]): row for row in read_jsonl(output_jsonl)}
        if output_jsonl.exists()
        else {}
    )
    pending = [row for row in requested if int(row["id"]) not in existing]
    for offset in range(0, len(pending), batch_size):
        batch = pending[offset : offset + batch_size]
        recognized = recognize(batch)
        if len(recognized) != len(batch):
            raise RuntimeError("Model returned a different number of results than requested")
        for source, result in zip(batch, recognized, strict=True):
            text = result.get("text")
            if not isinstance(text, str):
                raise RuntimeError(f"Model result for segment {source['id']} has no string text")
            existing[int(source["id"])] = {**source, **result}
        write_jsonl(output_jsonl, [existing[key] for key in sorted(existing)])
    return len(pending)
