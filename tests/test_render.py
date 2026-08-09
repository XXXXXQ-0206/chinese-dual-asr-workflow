from chinese_dual_asr.render import overlap_length, render_raw_text


def test_overlap_length() -> None:
    assert overlap_length("甲乙丙丁", "丙丁戊己") == 2
    assert overlap_length("甲", "甲") == 0


def test_render_only_removes_exact_fallback_overlap() -> None:
    rows = [
        {"id": 1, "text": "第一句第二句", "overlap_from_previous": False},
        {"id": 2, "text": "第二句第三句", "overlap_from_previous": True},
        {"id": 3, "text": "第四句", "overlap_from_previous": False},
    ]
    assert render_raw_text(rows) == "第一句第二句\n第三句\n第四句\n"
