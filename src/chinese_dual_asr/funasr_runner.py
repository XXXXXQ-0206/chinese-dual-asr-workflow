"""Optional raw Fun-ASR-Nano adapter. No model download or punctuation stage."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from .runner import run_checkpointed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output-jsonl", type=Path, required=True)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument(
        "--trust-remote-code",
        action="store_true",
        help="Allow custom model code only for a reviewed, trusted local model snapshot.",
    )
    args = parser.parse_args()
    try:
        from funasr import AutoModel
    except ImportError as exc:
        raise SystemExit(
            "Install the FunASR runtime from its upstream documentation before using this command."
        ) from exc
    model = AutoModel(
        model=str(args.model_dir),
        hub="hf",
        trust_remote_code=args.trust_remote_code,
        device=args.device,
        disable_update=True,
    )

    def recognize(batch: list[dict[str, Any]]) -> list[dict[str, Any]]:
        inputs = [str((args.manifest.parent / str(row["audio"])).resolve()) for row in batch]
        return list(
            model.generate(
                input=inputs,
                cache={},
                batch_size=len(batch),
                language="中文",
                itn=False,
            )
        )

    processed = run_checkpointed(args.manifest, args.output_jsonl, args.batch_size, recognize)
    print(f"Processed {processed} FunASR segments.")


if __name__ == "__main__":
    main()
