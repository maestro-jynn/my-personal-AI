"""Data contracts at the LLM-to-code boundary."""

from typing import Literal

from pydantic import BaseModel, Field

SectionName = Literal[
    "problem",
    "objective",
    "input_data",
    "approach",
    "architecture",
    "implementation",
    "challenges",
    "optimization",
    "evaluation",
    "results",
    "output",
    "limitations",
    "next_steps",
    "other",
]

SourceType = Literal["explicit", "inferred"]


class SemanticUnit(BaseModel):
    """One independently meaningful statement extracted from user input."""

    original_text: str = Field(min_length=1)
    rewritten_text: str = Field(min_length=1)
    local_intent: str = Field(min_length=1)
    section: SectionName

    # Position in the original input, never the order of the final presentation.
    source_order: int = Field(ge=1)
    source: SourceType
    evidence: str | None = None
    user_confirmed: bool = False
    confidence: float = Field(ge=0, le=1)


class OrderedSection(BaseModel):
    section: SectionName
    content: list[str]


class PresentationAnalysis(BaseModel):
    """Structured LLM output before deterministic validation and ordering."""

    global_intent: str = Field(min_length=1)
    presentation_type: Literal[
        "project_overview",
        "project_tutorial",
        "technical_report",
        "project_demo",
        "project_progress_update",
        "unknown",
    ]
    semantic_units: list[SemanticUnit] = Field(min_length=1)
    ambiguities: list[str] = []
