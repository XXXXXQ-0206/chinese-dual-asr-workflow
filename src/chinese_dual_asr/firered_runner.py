"""Optional raw FireRedASR2-AED adapter. No model download or punctuation stage."""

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
    parser.add_argument("--beam-size", type=int, default=3)
    args = parser.parse_args()
    try:
        from fireredasr2s.fireredasr2 import FireRedAsr2, FireRedAsr2Config
    except ImportError as exc:
        message = "Install the FireRedASR2 runtime from its upstream documentation."
        raise SystemExit(message) from exc
    config = FireRedAsr2Config(
        use_gpu=True,
        use_half=True,
        beam_size=args.beam_size,
        nbest=1,
        decode_max_len=0,
        softmax_smoothing=1.25,
        aed_length_penalty=0.6,
        eos_penalty=1.0,
        return_timestamp=False,
    )
    model = FireRedAsr2.from_pretrained("aed", str(args.model_dir), config)

    def recognize(batch: list[dict[str, Any]]) -> list[dict[str, Any]]:
        audio_paths = [str((args.manifest.parent / str(row["audio"])).resolve()) for row in batch]
        names = [f"segment_{int(row['id']):05d}" for row in batch]
        return list(model.transcribe(names, audio_paths))

    processed = run_checkpointed(args.manifest, args.output_jsonl, args.batch_size, recognize)
    print(f"Processed {processed} FireRedASR2-AED segments.")


if __name__ == "__main__":
    main()
