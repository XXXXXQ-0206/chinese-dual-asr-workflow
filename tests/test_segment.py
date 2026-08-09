import pytest

from chinese_dual_asr.segment import make_segments, prepare_segments


def test_prefers_silence_and_keeps_bounds_ordered() -> None:
    rows = make_segments(125.0, [(47.5, 48.0), (96.0, 96.4)])
    assert len(rows) == 3
    assert rows[0]["end"] == 47.5
    assert rows[1]["start"] == 48.0
    assert rows[-1]["end"] == 125.0
    assert all(float(row["end"]) > float(row["start"]) for row in rows)


def test_uses_overlap_for_continuous_speech() -> None:
    rows = make_segments(120.0, [])
    assert rows[1]["overlap_from_previous"] is True
    assert rows[1]["start"] == 55.0


def test_rejects_segments_outside_the_manifest_workspace(tmp_path) -> None:
    with pytest.raises(ValueError, match="segments-dir"):
        prepare_segments(
            tmp_path / "video.mp4",
            tmp_path / "audio.wav",
            tmp_path.parent / "segments",
            tmp_path / "manifest.jsonl",
        )
