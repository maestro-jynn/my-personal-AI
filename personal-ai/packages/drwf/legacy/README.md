# Legacy

Những file này là bản cũ, KHÔNG được import hay tham chiếu bởi code đang
chạy. Giữ lại để tham khảo lịch sử review, không phải để dùng.

- `orchestrator.py` — bản orchestrator review v1: không dùng pydantic,
  `plan_gate` có lỗ hổng Conclusion rỗng, `datetime.utcnow()`, log chung
  1 file. Đã thay thế hoàn toàn bằng `workflow_core/orchestrator.py`.
- `conclusion_contract.schema.json` / `worker_preflight.schema.json` —
  JSON Schema viết tay, nay chức năng do `workflow_core/models.py`
  (pydantic) đảm nhiệm. Bản mới được sinh tự động bằng
  `python -m workflow_core.gen_schemas` vào thư mục `schema/` —
  không sửa tay 2 nơi nữa.
