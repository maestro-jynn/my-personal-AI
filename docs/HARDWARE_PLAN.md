# Kế hoạch phần cứng — Silver Wolf

Cập nhật: **2026-11-19**. Người dùng xác nhận **đã mua máy chính theo cấu hình
PCMarket (PCM)** đã chọn. Ngày này là ngày xác nhận trong hội thoại, không phải
ngày mua trên hóa đơn. Cấu hình hiện tại dưới đây thay thế phương án RTX 5070 cũ.

## PHẦN 1 — Phần cứng hiện có và baseline triển khai

### MAIN — Desktop PCMarket, đã mua

- Trạng thái sở hữu: **đã mua**, theo xác nhận của người dùng.
- Cấu hình đã chọn: **AMD Ryzen 7 7800X3D + NVIDIA GeForce RTX 5060 Ti 16GB
  + RAM 32GB DDR5 + SSD NVMe 1TB + tản khí**.
- Không phải RTX 5070; không phải bản RTX 5060 Ti 8GB.
- Vai trò thiết kế: Control Plane, source of truth, AI local chính và gaming.
- Mua máy không đồng nghĩa đã cài đặt/kiểm thử Silver Wolf; trạng thái triển khai,
  OS thực tế, driver và health check **chưa xác minh trên máy**.

| Hạng mục | Cấu hình ghi nhận | Nguồn / mức xác nhận |
|---|---|---|
| CPU | AMD Ryzen 7 7800X3D (Tray) | Cấu hình PCM đã chọn |
| GPU | NVIDIA GeForce RTX 5060 Ti **16GB**; bản được đối chiếu: Zotac Twin Edge | GPU/VRAM theo cấu hình đã chọn; model cụ thể cần đối chiếu khi kiểm kê máy |
| RAM | **32GB DDR5** | Dung lượng theo lựa chọn nâng cấp; chưa xác nhận hãng, model, bus và số thanh thực giao |
| SSD | **NVMe 1TB** | Dung lượng/giao tiếp theo lựa chọn nâng cấp; chưa xác nhận hãng, model và thế hệ PCIe thực giao |
| Mainboard | Colorful BATTLE-AX B650M-PLUS WiFi V15 | Model trong cấu hình PCM đã đối chiếu; chưa kiểm kê thực giao |
| PSU | Einarex Axis Master L1 650W, 80 Plus Bronze, Semi-Modular | Model trong cấu hình PCM đã đối chiếu; chưa kiểm kê thực giao |
| Tản CPU | Cooler Master Hyper T620S (tản khí) | Model trong cấu hình PCM đã đối chiếu; chưa kiểm kê thực giao |
| Case | Xigmatek Aqua ML Black, kèm 3 quạt ARGB | Model trong cấu hình PCM đã đối chiếu; chưa kiểm kê thực giao |

Nguồn cấu hình:
https://pcmarket.vn/pc-amd-gaming-pro-ryzen-7-7800x3d-rtx-5060-ti-16gb

Giá đã đối chiếu trong trao đổi ngày 2026-11-13: **51.060.000 VND** cho lựa chọn
32GB/1TB/tản khí. Đây là giá tham khảo lịch sử, **không xác nhận số tiền thanh toán
thực tế**. Không tự cập nhật cấu hình đã mua từ trang bán hàng thay đổi theo thời gian.

Bản gốc từng ghi Apacer NOX 16GB DDR5-5200 và Hiksemi Wave 512GB NVMe Gen3;
**không dùng hai model base này làm thông số RAM/SSD của bản nâng cấp đã mua**.

### WORKER-01 — G5 GE, thiết bị hiện có

- Theo hồ sơ trước: Gigabyte G5 GE-51VN263SH, Intel i5-12500H,
  RTX 3050 Laptop 4GB, RAM 16GB, SSD 512GB.
- Vai trò thiết kế chuyển từ máy chính sang worker phụ cho build/test, tác vụ nền
  và các workload vừa tài nguyên.
- Ubuntu native, worker runtime và đăng ký node là **kế hoạch triển khai**,
  chưa phải trạng thái đang vận hành đã được xác minh.

### Baseline vận hành sau khi mua MAIN

1. MAIN có thể chạy Silver Wolf độc lập; chỉ dùng G5 làm worker khi bootstrap và
   kiểm tra kết nối thành công.
2. Control/policy/merge authority và dữ liệu authoritative ở MAIN. Worker không giữ
   bản dữ liệu duy nhất.
3. RTX 5060 Ti 16GB và RTX 3050 Laptop 4GB là **hai GPU riêng**; không cộng thành
   một GPU 20GB hoặc một vùng VRAM dùng chung.
4. Chọn model, quantization, context và concurrency bằng benchmark thực tế; không
   coi việc có 16GB VRAM là bằng chứng mọi model/tác vụ đều chạy được.
5. Gaming và AI local dùng chung GPU MAIN: queue/offload tác vụ nặng theo ngân sách
   tài nguyên. Không áp ràng buộc VRAM 4GB của laptop cho máy chính mới.
6. Windows 11 Pro + WSL2/Ubuntu trên MAIN giữ là phương án triển khai từ
   [MACHINE_BOOTSTRAP.md](MACHINE_BOOTSTRAP.md), chưa xác nhận đã cài đặt.
7. Kiểm kê trước triển khai: model/serial linh kiện, RAM DIMM/bus, SSD, OS, driver,
   filesystem và disk free. Không đánh dấu bootstrap COMPLETE chỉ vì đã mua máy.

---

## PHẦN 2 — Kiến trúc máy v2 (ĐÍCH tương lai, chỉ xây khi có phần cứng)

MAIN đã mua; phần này vẫn là thiết kế mở rộng, chưa xác nhận hệ phân tán đã chạy. Nguyên tắc cốt lõi: **machine ≠ agent**.

### Phân vai đích (mở rộng từ MAIN + G5; node thứ hai tùy chọn)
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
node TÙY CHỌN. MAIN có thể khởi chạy độc lập trước khi đăng ký G5 hoặc node bổ sung. Khi có
thêm máy: bật worker-runtime trên máy mới, đăng ký node, DRWF bắt đầu phân phối — không
viết lại. Mốc phần cứng mở khóa:
- **+1 compute node** → mở Worker≠Checker khác-máy + parallel module.
- **PC bàn thường trú (đã mua)** → có nền tảng để triển khai control plane; uptime 24/7 vẫn cần kiểm thử thực tế.
- **GPU VRAM ≥12GB** → chạy model local mạnh hơn (7B–14B), bớt phụ thuộc cloud.
- **WD Black** → tách hot/cold, archive/backup.

---

## PHẦN 3 — Lịch sử: baseline một laptop ngày 2026-09-25 (đã được thay thế)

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

