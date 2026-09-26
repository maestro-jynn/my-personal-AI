# Kế hoạch phần cứng — Personal AI (Kafka + DRWF)

Ngày: 2026-09-25. Tài liệu này tách 2 phần: (1) phần cứng THỰC TẾ hiện có + plan "đủ
dùng"; (2) kiến trúc máy v2 phân tán làm ĐÍCH tương lai (chỉ xây khi có phần cứng).

---

## PHẦN 1 — Hiện tại: làm đủ dùng trên MỘT máy

### Phần cứng thực tế
- **Máy chính: Gigabyte G5 GE-51VN263SH** (laptop gaming):
  - GPU: **NVIDIA RTX 3050 Laptop — 4GB VRAM** ← RÀNG BUỘC LỚN NHẤT.
  - CPU: Intel i5-12500H (12 nhân).
  - RAM: **16GB** (8GB gốc + 8GB độ thêm; còn 1 slot, max 64GB).
  - SSD 512GB, màn 15.6" FHD 144Hz.
- 1 notebook phụ (người dùng không tính là node thứ hai).
- CHƯA có: PC bàn thường trú, laptop thứ 2 dạng compute node, WD Black 4TB, mạng 2.5GbE.

### Ràng buộc quyết định: VRAM 4GB, không phải số máy
4GB VRAM rất chật cho LLM local. Hệ quả THỰC TẾ:
- Chạy được model **~3B quantized (Q4)** trên GPU (vd qwen2.5:3b, llama3.2:3b ~2.5GB).
  Model 7B sẽ tràn VRAM → chậm (offload sang RAM/CPU) hoặc không chạy trên GPU.
- **KHÔNG thể giữ nhiều model local cùng lúc trên GPU.** LLM + Whisper STT + TTS tranh
  4GB → phải NẠP LẦN LƯỢT, hoặc để STT/TTS chạy CPU, GPU dành cho LLM.
- RAM 16GB đủ cho hệ + một model nhỏ + vector store, nhưng chạy đồng thời nhiều thứ
  nặng sẽ chạm trần (đúng như cảnh báo RAM critical liên tục trong các session).

### Plan "đủ dùng" cho hiện tại
1. **Một máy = mọi thứ localhost.** "machine ≠ agent" VẪN đúng — chỉ là mọi node là
   localhost. Worker≠Checker độc lập bằng khác session/context/model (qua LiteLLM),
   KHÔNG cần 2 máy.
2. **Model nhỏ + nạp lần lượt.** LLM local ~3B trên GPU; STT (faster-whisper/PhoWhisper
   small) và TTS (Piper) ưu tiên CPU để không tranh VRAM. `OLLAMA_KEEP_ALIVE` hợp lý,
   `OLLAMA_MAX_LOADED_MODELS=1`.
3. **Cloud API cho việc nặng.** Role cần model mạnh (Header/Checker DRWF) → gọi cloud
   (Gemini free / OpenAI) qua LiteLLM; local chỉ là fallback offline. Đây là cách bù
   cho VRAM 4GB mà không cần nâng cấp.
4. **KHÔNG xây hạ tầng phân tán bây giờ:** không worker-runtime API, không node agent,
   không scheduler đa máy, không 2.5GbE. Trên 1 máy, "scheduler" chỉ là gọi hàm local.
5. **Parallelism thật (2 module cùng lúc) TẠM HOÃN** — trên 1 máy chạy tuần tự hoặc
   song song nhẹ. Đây là thứ node thứ 2 mở khóa, không phải bây giờ.

### Nâng cấp rẻ, đáng làm sớm (nếu muốn)
- **Thêm 1 thanh RAM nữa** (còn 1 slot) → 24–32GB: giảm hẳn cảnh báo RAM, cho phép chạy
  nhiều dịch vụ đồng thời hơn. Rẻ, hiệu quả cao.
- VRAM thì KHÔNG nâng được trên laptop (GPU hàn chết) → giới hạn model local là cố định
  cho tới khi đổi máy.

---

## PHẦN 2 — Kiến trúc máy v2 (ĐÍCH tương lai, chỉ xây khi có phần cứng)

Được recommend; giữ làm đích. Nguyên tắc cốt lõi: **machine ≠ agent**.

### Phân vai (khi có PC + 2 laptop + WD Black)
| Thiết bị | Vai trò |
|---|---|
| **Main PC** | CONTROL PLANE: Kafka gateway, DRWF orchestrator, Intent Router, LiteLLM, Scheduler, Contracts/Spec/Steering, Memory/DB, deterministic verification, **merge authority** |
| **Laptop 1** | Compute Node A (Worker/Checker/local AI tùy task) |
| **Laptop 2** | Compute Node B (Worker/Checker/Test/Research tùy task) |
| **WD Black 4TB** | datasets / models / artifacts / log-archive / backups (warm-cold) |
| **SSD (PC)** | hot data: git, DRWF state, DB, vector DB active, worktree, docker volumes |
| Cloud | OpenAI / Claude / Gemini |
| Ollama | fallback local / private workloads |

### Nguyên tắc v2 (giữ nguyên)
- **Machine ≠ Agent, Role ≠ Machine.** Scheduler/DRWF quyết agent chạy node nào theo
  capabilities. Thêm máy = `register NODE-C`, không sửa kiến trúc.
- **Control authority không bao giờ rời PC.** Laptop thực thi, AI đề xuất, Checker đánh
  giá — nhưng `merge_decision()` là deterministic code trên PC.
- **Worker ≠ Checker** khớp đẹp với 2 laptop: khác session + context + workspace +
  process + machine + model/provider.
- **Laptop chết → hệ thống vẫn còn state** (state ở PC, không ở laptop).
- **Parallel module**: A//B trên 2 node → C sau — đây là lúc 2 laptop thật sự tăng tốc.
- **SSH = kênh quản lý/debug, KHÔNG phải workflow protocol.** DRWF gọi worker-runtime
  API (`POST /jobs`, `GET /jobs/{id}`, `/health`, `/capabilities`).
- **DB orchestrator KHÔNG đặt trên HDD** — chỉ warm/cold data lên WD Black.

### Cầu nối hiện tại → v2 (không phá kiến trúc)
Thiết kế v2 "single-machine friendly": mọi thứ là control plane trên 1 máy, laptop là
node TÙY CHỌN. Nên bản hiện tại (Phần 1) CHÍNH LÀ v2 co về 1 node localhost. Khi có
thêm máy: bật worker-runtime trên máy mới, đăng ký node, DRWF bắt đầu phân phối — không
viết lại. Mốc phần cứng mở khóa:
- **+1 compute node** → mở Worker≠Checker khác-máy + parallel module.
- **PC bàn thường trú** → control plane uptime cao (24/7, cron/webhook ổn định).
- **GPU VRAM ≥12GB** → chạy model local mạnh hơn (7B–14B), bớt phụ thuộc cloud.
- **WD Black** → tách hot/cold, archive/backup.
