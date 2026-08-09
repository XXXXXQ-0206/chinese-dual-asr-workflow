"""Extract 16 kHz mono audio and split at silence-aware boundaries."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from .io import run_command, write_jsonl

MIN_SEGMENT_SECONDS = 15.0
PREFERRED_SEGMENT_SECONDS = 48.0
MAX_SEGMENT_SECONDS = 58.0
FALLBACK_OVERLAP_SECONDS = 3.0


def get_duration_seconds(audio_path: Path) -> float:
    result = run_command(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(audio_path),
        ],
        capture=True,
    )
    return float(result.stdout.strip())


def find_silences(audio_path: Path) -> list[tuple[float, float]]:
    result = run_command(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(audio_path),
            "-af",
            "silencedetect=noise=-35dB:d=0.25",
            "-f",
            "null",
            "-",
        ],
        capture=True,
    )
    pending_start: float | None = None
    intervals: list[tuple[float, float]] = []
    for line in result.stderr.splitlines():
        start_match = re.search(r"silence_start:\s*([0-9.]+)", line)
        if start_match:
            pending_start = float(start_match.group(1))
            continue
        end_match = re.search(r"silence_end:\s*([0-9.]+)", line)
        if end_match and pending_start is not None:
            intervals.append((pending_start, float(end_match.group(1))))
            pending_start = None
    return intervals


def make_segments(
    duration: float, silences: list[tuple[float, float]]
) -> list[dict[str, float | bool]]:
    """Prefer silences; retain a short overlap only when speech never pauses."""
    segments: list[dict[str, float | bool]] = []
    cursor = 0.0
    while cursor < duration - 0.05:
        if duration - cursor <= MAX_SEGMENT_SECONDS:
            segments.append({"start": cursor, "end": duration, "overlap_from_previous": False})
            break
        candidates = [
            interval
            for interval in silences
            if interval[0] >= cursor + MIN_SEGMENT_SECONDS
            and interval[1] <= cursor + MAX_SEGMENT_SECONDS
        ]
        if candidates:
            silence_start, silence_end = min(
                candidates,
                key=lambda interval: abs(interval[0] - (cursor + PREFERRED_SEGMENT_SECONDS)),
            )
            segments.append({"start": cursor, "end": silence_start, "overlap_from_previous": False})
            cursor = silence_end
            continue
        end = min(cursor + MAX_SEGMENT_SECONDS, duration)
        segments.append({"start": cursor, "end": end, "overlap_from_previous": bool(segments)})
        cursor = max(cursor + 0.1, end - FALLBACK_OVERLAP_SECONDS)
    return segments


def prepare_segments(
    video: Path, audio: Path, segments_dir: Path, manifest: Path
) -> dict[str, float | int]:
    """Generate audio segments and a portable, relative-path manifest."""
    try:
        segments_dir.relative_to(manifest.parent)
    except ValueError as exc:
        raise ValueError("segments-dir must be located inside manifest's parent directory") from exc
    audio.parent.mkdir(parents=True, exist_ok=True)
    segments_dir.mkdir(parents=True, exist_ok=True)
    if not audio.exists():
        run_command(
            [
                "ffmpeg",
                "-y",
                "-hide_banner",
                "-i",
                str(video),
                "-vn",
                "-ar",
                "16000",
                "-ac",
                "1",
                "-acodec",
                "pcm_s16le",
                str(audio),
            ]
        )
    duration = get_duration_seconds(audio)
    segment_rows = make_segments(duration, find_silences(audio))
    manifest_rows: list[dict[str, Any]] = []
    for index, segment in enumerate(segment_rows, start=1):
        output_path = segments_dir / f"segment_{index:05d}.wav"
        if not output_path.exists():
            run_command(
                [
                    "ffmpeg",
                    "-y",
                    "-hide_banner",
                    "-ss",
                    f"{segment['start']:.3f}",
                    "-to",
                    f"{segment['end']:.3f}",
                    "-i",
                    str(audio),
                    "-ar",
                    "16000",
                    "-ac",
                    "1",
                    "-acodec",
                    "pcm_s16le",
                    str(output_path),
                ]
            )
        manifest_rows.append(
            {
                "id": index,
                "audio": output_path.relative_to(manifest.parent).as_posix(),
                "start": round(float(segment["start"]), 3),
                "end": round(float(segment["end"]), 3),
                "overlap_from_previous": bool(segment["overlap_from_previous"]),
            }
        )
    write_jsonl(manifest, manifest_rows)
    return {
        "duration_s": round(duration, 3),
        "segments": len(manifest_rows),
        "fallback_boundaries": sum(bool(row["overlap_from_previous"]) for row in manifest_rows),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--audio", type=Path, required=True)
    parser.add_argument("--segments-dir", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    print(
        json.dumps(
            prepare_segments(args.video, args.audio, args.segments_dir, args.manifest),
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
