from chinese_dual_asr.review import build_review_rows


def test_pairs_by_segment_id_without_selecting_a_winner() -> None:
    rows = build_review_rows(
        [{"id": 2, "text": "乙", "start": 1, "end": 2}],
        [{"id": 1, "text": "甲", "start": 0, "end": 1}, {"id": 2, "text": "丙"}],
    )
    assert [row["id"] for row in rows] == [1, 2]
    assert rows[1]["funasr_raw"] == "乙"
    assert rows[1]["firered_raw"] == "丙"
    assert rows[1]["editorial_decision"] == ""
