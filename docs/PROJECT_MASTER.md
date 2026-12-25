# PROJECT MASTER — Kafka

**Điểm vào duy nhất. Cập nhật:** 2026-12-23.  
**Phạm vi sản phẩm:** companion cá nhân, một chủ sở hữu/người dùng.

## Mục tiêu

Kafka là local-first companion có persona, memory, chat chữ, chủ động có kiểm soát và voice. DRWF là hệ thống thực thi tác vụ có kiểm chứng, sẽ được nối vào Phase 8; không chạy trong đường hội thoại thông thường.

Triết lý: deterministic control và evidence quanh khả năng sinh xác suất. Dữ liệu cá nhân được lưu dưới dạng memory/RAG, không “học” bằng cách tự sửa trọng số. Fine-tune chỉ là nhánh nghiên cứu riêng, không phải điều kiện để companion hoạt động.

## Lộ trình hiện hành — Phase 0–8

1. **Phase 0:** persona, quy ước và ranh giới an toàn.
2. **Phase 1:** memory và quyền xem/sửa/xóa.
3. **Phase 2:** chat chữ ổn định.
4. **Phase 3:** đánh giá chat và memory.
5. **Phase 4:** chủ động có opt-in và giới hạn.
6. **Phase 5:** đánh giá chủ động.
7. **Phase 6:** voice.
8. **Phase 7:** đánh giá voice và trải nghiệm tổng thể.
9. **Phase 8:** nối DRWF với capability, approval và evidence.

Phase 0–8 là hệ mốc duy nhất cho Kafka companion. Các nhãn C0–C4 cũ đã lỗi thời. Nội dung, nguồn tham khảo, gates và kế hoạch đánh giá nằm trong [KAFKA_COMPANION_DESIGN.md](KAFKA_COMPANION_DESIGN.md).

## Model và máy

Model serving dự kiến: Ollama qwen3.5:9b-q4_K_M. Cấu hình đã được đồng bộ trong code và file mẫu; đây chưa phải xác nhận đã tải đúng model. Trước khi nghiệm thu Phase 2 phải kiểm model/tag/digest, chạy doctor xanh và lưu transcript chat thật trên PC đích.

Máy companion dự kiến: Ryzen 7 7800X3D, RTX 5060 Ti 16GB, RAM 32GB. G5 RTX 3050 4GB là máy phụ/thiết bị cũ, không phải giả định phần cứng chính. Đây là thông tin cấu hình kế hoạch, chưa phải benchmark.

## Nguyên tắc

- Persona, quy ước, memory, transcript và voice config có vòng đời/quyền cập nhật riêng.
- Kafka nói thật mình là AI khi được hỏi nghiêm túc; thoát vai khi có dấu hiệu khủng hoảng.
- Chủ động chỉ gửi khi người dùng opt-in; không gây tội lỗi, chiếm hữu hoặc níu kéo.
- Persona lấy cảm hứng từ Kafka HSR; trải nghiệm hội thoại lấy cảm hứng từ companion kiểu Neuro (liên tục ngữ cảnh, phản ứng nhanh, đối đáp có cá tính), không gồm game/stream.
- Chat chữ ổn định và được đánh giá trước khi đầu tư voice.
- DRWF chỉ nhận tác vụ có quyền/evidence phù hợp; chưa cấp quyền merge.
- Không tuyên bố năng lực đã đạt nếu chưa có log và transcript tái lập.

## Trạng thái và điểm chặn

Đã chỉnh prompt safety, farewell, text-only default, setup profile, model tag trong config mẫu và TTS temp/synthesis. Chưa có bằng chứng chạy trên PC. `llm.py` trên GitHub vẫn dùng `ChatOllama.invoke`; `think:false`, hủy stream và timeout first-token/idle chưa được hợp nhất.

**Cổng local đang chặn nghiệm thu:** tạo Git baseline cục bộ và branch riêng; cài model đúng tag, ghi digest; chạy doctor; lấy NDJSON thô mặc định và với think:false; lưu transcript thật. Chỉ sau đó mới khóa cấu hình triển khai Phase 0–2. Không coi các thay đổi trên GitHub là baseline cục bộ của máy.

## Tài liệu

- [Kafka Companion Design — Phase 0–8](KAFKA_COMPANION_DESIGN.md)
- [GitHub companion reference catalog](COMPANION_REFERENCE_REPOS.md)
- [Tầm nhìn dài hạn P1–P11 — frozen](LONG_TERM_VISION_FROZEN.md)
- [Task thực thi trên máy chính](EXECUTION_TASKS.md)
- [Hardware plan](HARDWARE_PLAN.md)
- [Verification Layer](SPEC_verification-layer.md)
- [Architecture paper](ARCHITECTURE_PAPER.md)
- [Idea backlog](IDEA_BACKLOG.md)
- Mã chạy: [personal-ai/](../personal-ai/)
