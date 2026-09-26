"""Run with: python -m intent_clarify.demo"""

import sys

from .models import PresentationAnalysis, SemanticUnit
from .pipeline import build_outline


def main() -> None:
    # PowerShell hosts may default to a legacy code page that cannot print Vietnamese.
    if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
        reconfigure = getattr(sys.stdout, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding='utf-8')

# In production, this object comes from an LLM using structured output.
    analysis = PresentationAnalysis(
        global_intent="Introduce a project for detecting repeated file content.",
        presentation_type="project_overview",
        semantic_units=[
            SemanticUnit(
                original_text="Project của tôi dùng để phát hiện nội dung bị lặp trong file.",
                rewritten_text="Xây dựng hệ thống phát hiện nội dung lặp trong file.",
                local_intent="project_purpose",
                section="objective",
                source_order=1,
                source="explicit",
                confidence=0.99,
            ),
            SemanticUnit(
                original_text="Tôi đọc toàn bộ file trong thư mục, sau đó dùng regex.",
                rewritten_text=(
                    "Hệ thống đọc các file trong thư mục và dùng regex để phát hiện mẫu lặp."
                ),
                local_intent="detection_method",
                section="approach",
                source_order=2,
                source="explicit",
                confidence=0.95,
            ),
            SemanticUnit(
                original_text="Lúc đầu regex chạy khá chậm nên tôi cache phần compile.",
                rewritten_text="Cache regex đã compile để giảm chi phí xử lý.",
                local_intent="performance_optimization",
                section="optimization",
                source_order=3,
                source="explicit",
                confidence=0.94,
            ),
            SemanticUnit(
                original_text="Hệ thống xử lý được 149 file, trong đó có 52 file bị lỗi lặp.",
                rewritten_text="Đã xử lý 149 file và phát hiện 52 file có nội dung lặp.",
                local_intent="report_result",
                section="results",
                source_order=4,
                source="explicit",
                evidence="Hệ thống xử lý được 149 file, trong đó có 52 file bị lỗi lặp.",
                confidence=0.99,
            ),
        ],
    )

    outline, missing_sections, validation_errors = build_outline(analysis)

    print("=== OUTLINE ===")
    for section in outline:
        print(f"\n{section.section.upper()}")
        for item in section.content:
            print(f"- {item}")

    print("\n=== MISSING SECTIONS ===")
    print(missing_sections)
    print("\n=== VALIDATION ERRORS ===")
    print(validation_errors)


if __name__ == "__main__":
    main()
