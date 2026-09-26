"""
Test cho intent_clarify: semantic segmentation + presentation outline.
"""
import pytest
from pydantic import ValidationError

from intent_clarify.models import PresentationAnalysis, SemanticUnit
from intent_clarify.pipeline import (
    SECTION_ORDER,
    build_outline,
    validate_units,
)


def _unit(**overrides):
    base = {
        "original_text": "toi lam X bang Y",
        "rewritten_text": "lam X bang Y",
        "local_intent": "approach",
        "section": "approach",
        "source_order": 1,
        "source": "explicit",
        "confidence": 0.9,
    }
    base.update(overrides)
    return SemanticUnit(**base)


def _analysis(units):
    return PresentationAnalysis(
        global_intent="Gioi thieu du an phat hien file lap",
        presentation_type="project_overview",
        semantic_units=units,
    )


# --- validate_units ---------------------------------------------------------

def test_unconfirmed_inference_is_flagged():
    errors = validate_units([
        _unit(source="inferred", user_confirmed=False),
    ])
    assert len(errors) == 1
    assert "Unconfirmed inference" in errors[0]


def test_confirmed_inference_not_flagged():
    errors = validate_units([
        _unit(source="inferred", user_confirmed=True),
    ])
    assert errors == []


def test_result_without_evidence_is_flagged():
    errors = validate_units([
        _unit(section="results", evidence=None),
    ])
    assert len(errors) == 1
    assert "needs evidence" in errors[0]


def test_result_with_evidence_ok():
    errors = validate_units([
        _unit(section="results", evidence="149 file, 52 loi"),
    ])
    assert errors == []


# --- build_outline ----------------------------------------------------------

def test_outline_groups_by_section_and_sorts():
    analysis = _analysis([
        _unit(section="results", source_order=5, evidence="149 file, 52 loi"),
        _unit(section="objective", source_order=1),
        _unit(section="approach", source_order=2),
    ])
    outline, missing, errors = build_outline(analysis)

    sections = [s.section for s in outline]
    assert sections == ["objective", "approach", "results"]
    assert errors == []
    assert missing == ["problem"]


def test_core_sections_missing_reported():
    analysis = _analysis([_unit(section="results")])
    _, missing, _ = build_outline(analysis)
    assert set(missing) == {"problem", "objective", "approach"}


def test_outline_content_sorted_by_source_order():
    analysis = _analysis([
        _unit(section="approach", source_order=3),
        _unit(section="approach", source_order=1),
        _unit(section="approach", source_order=2),
    ])
    outline, _, _ = build_outline(analysis)
    assert outline[0].content == [
        "lam X bang Y",
        "lam X bang Y",
        "lam X bang Y",
    ]


def test_outline_ignores_other_sections_in_order():
    analysis = _analysis([
        _unit(section="other", source_order=1),
        _unit(section="objective", source_order=2),
    ])
    outline, _, _ = build_outline(analysis)
    # "other" co SECTION_ORDER = 99, phai nam cuoi
    assert [s.section for s in outline] == ["objective", "other"]


# --- model validation -------------------------------------------------------

def test_semantic_unit_requires_positive_source_order():
    with pytest.raises(ValidationError):
        _unit(source_order=0)


def test_semantic_unit_rejects_invalid_confidence():
    with pytest.raises(ValidationError):
        _unit(confidence=1.5)


def test_semantic_unit_rejects_invalid_section():
    with pytest.raises(ValidationError):
        _unit(section="not_a_section")


def test_presentation_analysis_requires_nonempty_units():
    with pytest.raises(ValidationError):
        _analysis([])


def test_section_order_has_no_ties():
    # Moi section phai co thu tu rieng, khong duoc trung - de outline on dinh.
    assert len(SECTION_ORDER.values()) == len(set(SECTION_ORDER.values()))
