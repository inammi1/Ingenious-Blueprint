from scripts.extract_layout_drawings import (
    compare_reference_sets,
    extract_reference_designators,
    parse_page_metadata,
    token_references,
)


def test_token_references_handles_concatenated_labels_without_board_id_false_positive():
    assert token_references("R1866TP1864") == ["R1866", "TP1864"]
    assert token_references("TP1435TP1415") == ["TP1435", "TP1415"]
    assert token_references("1C15007E") == []


def test_extract_reference_designators_preserves_vector_location():
    words = [(10.0, 20.0, 30.0, 40.0, "R12", 0, 0, 0)]

    references = extract_reference_designators(words)

    assert references == [
        {
            "reference": "R12",
            "prefix": "R",
            "category": "resistor",
            "category_confidence": "high",
            "occurrence_count": 1,
            "locations": [
                {
                    "bbox_points": {"x0": 10.0, "y0": 20.0, "x1": 30.0, "y1": 40.0},
                    "source_token": "R12",
                }
            ],
        }
    ]


def test_parse_page_metadata_normalizes_mirrored_bottom_placement_label():
    text = """
    / R8AA / [bpMOTTOB] - PCB:
    A4L / 1.54 / mirrored
    kalidu2 / 2025-12-01 02:41
    """

    metadata = parse_page_metadata(text, "15007E_--_LPL", [])

    assert metadata["plot_kind"] == "component_placement_plot"
    assert metadata["side"] == "bottom"
    assert metadata["layer"] == "BPBOTTOM"
    assert metadata["mirrored"] is True
    assert metadata["plot_format"] == "A4L"
    assert metadata["plot_version"] == "1.54"
    assert metadata["generated_at"] == "2025-12-01T02:41"


def test_parse_page_metadata_infers_assembly_side_from_dmc_marker():
    references = [{"reference": "DMC2"}]

    metadata = parse_page_metadata(
        "Assembly plot: / Device No: [01]",
        "15007E_--_LPL",
        references,
    )

    assert metadata["plot_kind"] == "assembly_plot"
    assert metadata["side"] == "top"
    assert metadata["device_no"] == "01"


def test_compare_reference_sets_reports_missing_and_unexpected_references():
    expected = {"reference_designators": [{"reference": "R1"}, {"reference": "C1"}]}
    actual = {"reference_designators": [{"reference": "R1"}, {"reference": "D1"}]}

    comparison = compare_reference_sets(expected, actual, "test")

    assert comparison["match"] is False
    assert comparison["missing_sample"] == ["C1"]
    assert comparison["unexpected_sample"] == ["D1"]