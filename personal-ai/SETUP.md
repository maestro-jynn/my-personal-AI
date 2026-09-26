# SETUP — Hướng dẫn chi tiết (Personal AI: Kafka + DRWF)

Hướng dẫn đầy đủ để đưa dự án lên **máy chính** và chạy được ngay. Làm theo thứ tự.

---

## 0. Điều kiện tiên quyết

| Thành phần | Yêu cầu | Ghi chú |
|---|---|---|
| Python | ≥ 3.10 | `python --version` |
| Ollama | đã cài + đang chạy | [ollama.com](https://ollama.com) — bộ não local của Kafka |
| RAM | ≥ 16 GB khuyến nghị | model 7B cần ~5-6 GB; 3B cho máy yếu |
| GPU (tùy chọn) | NVIDIA / Apple Silicon | tăng tốc STT + LLM; không có thì chạy CPU |
| Micro + loa | để dùng giọng nói | thiếu thì Kafka tự chuyển chế độ gõ chữ |

---

## 1. Lấy code về máy chính

Copy cả thư mục `personal-ai/` sang máy chính (qua git, USB, hoặc nén zip).
Nếu dùng git: khởi tạo repo và push, rồi clone ở máy chính.

---

## 2. Cài đặt (một lệnh)

**Windows (PowerShell):**
```powershell
cd personal-ai
powershell -ExecutionPolicy Bypass -File scripts\setup.ps1
```

**Linux/macOS:**
```bash
cd personal-ai
bash scripts/setup.sh
```

Script làm 4 việc: tạo `.venv` → cài deps DRWF + Kafka → tạo `.env` → chạy doctor.

### Nếu muốn làm thủ công (từng bước)

```bash
python -m venv .venv
# Windows:  .\.venv\Scripts\Activate.ps1
# Linux:    source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e "./packages/drwf[dev]"
python -m pip install -r "./packages/kafka-app/requirements.txt"
cp .env.example .env        # Windows: Copy-Item .env.example .env
```

---

## 3. Cấu hình `.env`

Mở `.env` và điền. Tối thiểu cần:

- `MODEL_NAME` — model Ollama cho Kafka. Chọn theo máy:
  - Máy yếu / không GPU: `qwen2.5:3b` hoặc `llama3.2:3b`
  - Máy ≥16GB RAM: `qwen2.5:7b`
  - Có GPU ≥12GB: `qwen2.5:14b`
- `STT_DEVICE` = `cpu` (mặc định) hoặc `cuda` nếu có GPU NVIDIA.
- DRWF: nếu dùng cloud, điền `OPENAI_API_KEY` (hoặc `ANTHROPIC_API_KEY`) và đặt
  `DRWF_LLM_PROVIDER`. Chưa có key thì để nguyên — DRWF sẽ escalate thay vì crash.

---

## 4. Pull model Ollama

```bash
ollama serve            # nếu chưa chạy nền
ollama pull qwen2.5:7b  # hoặc model bạn đặt trong MODEL_NAME
```

---

## 5. Preflight — kiểm tra trước khi chạy

```bash
python scripts/doctor.py
```

Đọc kết quả:
- `[OK]` = đạt · `[!]` = cảnh báo (chạy được, nên xem) · `[X]` = lỗi phải sửa.
- Exit code 0 = sẵn sàng.

---

## 6. Chạy

**Kafka (trợ lý giọng nói):**
```bash
python packages/kafka-app/Main.py
```
Gõ `thoát` / `exit` / `quit` để dừng. Không có micro/STT → tự chuyển chế độ gõ chữ.
Không có TTS → chỉ trả lời bằng chữ.

**DRWF (chạy pipeline / test):**
```bash
cd packages/drwf
python -m workflow_core.demo         # demo end-to-end với FakeClient (không cần API)
python -m pytest -q                  # chạy test
python -m workflow_core.gen_schemas  # sinh lại JSON schema
```

---

## 7. Xử lý lỗi thường gặp

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| `No module named pytest` | chưa cài nhóm dev | `pip install -e "./packages/drwf[dev]"` |
| Kafka báo "TTS chưa sẵn sàng" | thiếu piper hoặc model TTS | kiểm tra `TTS_MODEL_PATH`, cài `piper-tts` |
| Kafka báo "STT chưa sẵn sàng" | thiếu faster-whisper | `pip install faster-whisper` |
| LLM không phản hồi / timeout | Ollama chưa chạy hoặc chưa pull model | `ollama serve` + `ollama pull <model>` |
| Chậm/đơ khi chạy model lớn | model quá nặng so với RAM | đổi `MODEL_NAME` sang bản nhỏ hơn (3b/7b) |
| DRWF trả `escalated_to_user` | thiếu API key / provider | điền key vào `.env` hoặc dùng provider khác |

---

## 8. Ghi chú về DRWF (đã vá test_evidence)

DRWF giờ **không merge dựa trên số liệu test do LLM tự khai**. Muốn pipeline
merge, phải truyền một `test_runner` thật chạy pytest trên artifact:

```python
from workflow_core.orchestrator import run_pipeline, DecisionLogger

def my_runner(artifact):
    # chạy pytest THẬT trên code Worker sinh ra, trả về số liệu thật
    return {"total": N, "passed": P, "failed": F}

run_pipeline(spec, DecisionLogger(), client=..., test_runner=my_runner)
```

Không có `test_runner` → mọi merge bị chặn (đúng thiết kế: không tin số LLM khai).
Đây là seam cần hoàn thiện: viết `my_runner` chạy pytest trong sandbox trên máy chính.
