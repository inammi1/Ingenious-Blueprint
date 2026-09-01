from scripts.enhance_poc_extract import (
    extract_sc_actual,
    extract_sc_summary,
    validate_sc_checksum,
)


def test_sc_checksum_normalizes_drawing_notation_and_excludes_summary_labels():
    text = """
    6.5 SC/F P3
    SLOT SC/F P3
    SC/L P1
    SC/L - Special characteristics related to legal requirements = 02
    SC/F - Special characteristics related to functions =02
    """

    assert extract_sc_summary(text) == {"SC_L": 2, "SC_F": 2}
    assert extract_sc_actual(text) == {"SC_S": 0, "SC_L": 1, "SC_F": 2, "IC_P": 0}

    result = validate_sc_checksum(
        text,
        {"SC_S": 0, "SC_L": 2, "SC_F": 3, "IC_P": 0},
    )

    assert result.status == "fail"
    assert result.details["mismatches"] == [
        {"type": "SC_L", "expected": 2, "found": 1}
    ]


def test_sc_checksum_passes_when_callouts_match_printed_counts():
    text = """
    A SC/F P3
    B SC/F P2
    SC/F - Special characteristics related to functions =02
    """

    result = validate_sc_checksum(text)

    assert result.status == "pass"
    assert result.details["actual_callouts"]["SC_F"] == 2


def test_sc_checksum_is_not_evaluable_without_readable_printed_count():
    text = "SC/S - Special characteristics related to safety = .."

    result = validate_sc_checksum(text)

    assert result.status == "not_evaluable"