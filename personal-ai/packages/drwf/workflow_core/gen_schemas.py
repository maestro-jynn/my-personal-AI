"""
Sinh JSON Schema tu pydantic models (workflow_core.models) ra file .schema.json.

Chay:
    python -m workflow_core.gen_schemas

Dau ra:
    schema/conclusion_contract.schema.json
    schema/worker_preflight.schema.json

Ly do: truoc day co 2 file JSON Schema viet tay o root, khong dong bo voi
pydantic models -> 2 "nguon su that" mau thuan. Nay JSON Schema duoc sinh
tu dong tu Model.model_json_schema() de luon khop voi code.
"""

from __future__ import annotations

import json
import pathlib

from workflow_core.models import Conclusion, WorkerPreflight


def _dump(model_cls, path: pathlib.Path) -> None:
    schema = model_cls.model_json_schema()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(schema, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Da ghi: {path}")


def main() -> None:
    out_dir = pathlib.Path(__file__).resolve().parent.parent / "schema"
    _dump(Conclusion, out_dir / "conclusion_contract.schema.json")
    _dump(WorkerPreflight, out_dir / "worker_preflight.schema.json")


if __name__ == "__main__":
    main()
