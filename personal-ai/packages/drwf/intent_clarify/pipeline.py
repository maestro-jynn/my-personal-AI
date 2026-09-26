"""Deterministic validation, grouping, and ordering for clarified intent."""

from collections import defaultdict

from .models import OrderedSection, PresentationAnalysis, SectionName, SemanticUnit

SECTION_ORDER: dict[SectionName, int] = {
    "problem": 1,
    "objective": 2,
    "input_data": 3,
    "approach": 4,
    "architecture": 5,
    "implementation": 6,
    "challenges": 7,
    "optimization": 8,
    "evaluation": 9,
    "results": 10,
    "output": 11,
    "limitations": 12,
    "next_steps": 13,
    "other": 99,
}

CORE_SECTIONS: tuple[SectionName, ...] = (
    "problem",
    "objective",
    "approach",
    "results",
)


def validate_units(units: list[SemanticUnit]) -> list[str]:
    """Return policy violations that need clarification before rewriting."""
    errors: list[str] = []
    for unit in units:
        if unit.source == "inferred" and not unit.user_confirmed:
            errors.append(f"Unconfirmed inference: {unit.rewritten_text}")
        if unit.section == "results" and not unit.evidence:
            errors.append(f"Result needs evidence: {unit.rewritten_text}")
    return errors


def build_outline(
    analysis: PresentationAnalysis,
) -> tuple[list[OrderedSection], list[SectionName], list[str]]:
    """Build a stable outline from structured model output."""
    errors = validate_units(analysis.semantic_units)
    grouped: dict[SectionName, list[SemanticUnit]] = defaultdict(list)

    for unit in analysis.semantic_units:
        grouped[unit.section].append(unit)

    outline = [
        OrderedSection(
            section=section,
            content=[
                unit.rewritten_text
                for unit in sorted(units, key=lambda item: item.source_order)
            ],
        )
        for section, units in sorted(
            grouped.items(), key=lambda item: SECTION_ORDER[item[0]]
        )
    ]
    missing = [section for section in CORE_SECTIONS if section not in grouped]
    return outline, missing, errors
