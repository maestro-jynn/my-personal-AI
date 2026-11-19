# SILVER WOLF — MACHINE BOOTSTRAP RUNBOOK

> Mục tiêu: runbook để người hoặc coding agent có thể dựng Silver Wolf từ phần cứng mới theo đúng thứ tự, có kiểm tra và dừng an toàn khi phát hiện sai lệch.
>
> Nguyên tắc: **idempotent, observable, deny-by-default, backend-first**. Không tự ý sửa BIOS/partition/xóa dữ liệu/format disk/cấp quyền admin rộng nếu chưa có xác nhận.

---

## 0. Baseline topology

> Cập nhật 2026-11-19: người dùng xác nhận đã mua MAIN theo cấu hình PCMarket.
> Baseline phần cứng authoritative: [HARDWARE_PLAN.md](HARDWARE_PLAN.md).
> Trạng thái sở hữu đã xác nhận; OS, driver và triển khai Silver Wolf chưa được
> kiểm tra trên máy. Checklist bên dưới vẫn chưa hoàn tất.

### MAIN — Desktop
- Vai trò: Control Plane + source of truth + heavy AI + gaming.
- OS dự kiến: Windows 11 Pro (chưa xác minh bản cài thực tế).
- Linux runtime dự kiến: WSL2 + Ubuntu LTS (chưa xác nhận đã cài).
- Trạng thái: đã mua tại PCMarket (PCM), xác nhận ngày 2026-11-19.
- CPU: AMD Ryzen 7 7800X3D.
- GPU: NVIDIA RTX 5060 Ti **16GB**.
- RAM: **32GB DDR5**; model, bus và số thanh thực giao chờ kiểm kê.
- SSD: **NVMe 1TB**; model thực giao chờ kiểm kê.
- Tản CPU: tản khí; các model linh kiện PCM đã đối chiếu được ghi tại HARDWARE_PLAN.md.
- Cold/archive: WD Black 4TB.
- Chạy: Silver Wolf Core, API, scheduler, model router, verification, DB, vector DB, active models, observability, UI sau này.

### WORKER-01 — G5 GE
- Vai trò: Linux worker node.
- OS dự kiến: Ubuntu LTS native (chưa xác nhận đã cài).
- CPU: i5-12500H.
- RAM: 16GB.
- GPU: RTX 3050 Laptop 4GB.
- SSD: 512GB.
- Chạy: worker runtime, Docker jobs, build/test, OCR/embedding nhẹ, background agents, auxiliary CUDA jobs.

> G5 được phân vai WORKER-01 trong thiết kế; chưa xác nhận worker runtime đang chạy.

### Invariant
- MAIN có thể chạy độc lập khi WORKER-01 offline.
- Worker không giữ bản dữ liệu duy nhất.
- Merge authority / policy authority / secrets root không rời MAIN.
- Không coi RTX 5060 Ti + RTX 3050 như một GPU hợp nhất.

---

## 1. STOP CONDITIONS — phải dừng và báo người dùng

Agent/setup script PHẢI dừng nếu gặp một trong các tình huống sau:
1. Có nguy cơ format/xóa partition có dữ liệu.
2. Driver NVIDIA/CUDA không nhận đúng GPU.
3. WSL2 virtualization không khả dụng.
4. Không xác định được ổ nào là SSD hệ thống / HDD archive.
5. Repo hoặc checksum/config khác với expected state.
6. Cần secret/API key nhưng chưa được cung cấp qua kênh an toàn.
7. Cần mở port ra Internet.
8. Cần mount Docker socket/host root rộng.
9. Health check đỏ ở dependency cốt lõi.
10. Spec thực tế khác registry mà chưa được user xác nhận.

Không được “tự sửa cho chạy” bằng cách tắt firewall, chmod 777, disable TLS, expose admin API hoặc hardcode secret.

---

## 2. Stage A — Hardware & firmware inventory

Trên từng node, ghi inventory:
- hostname
- OS/build
- CPU
- RAM
- GPU + VRAM
- disk + filesystem + free space
- NIC + link speed
- BIOS/UEFI version
- NVIDIA driver
- CUDA runtime (nếu có)
- virtualization support
- thermal/power telemetry availability

Output chuẩn:
```json
{
  "node_id": "main|g5-ge",
  "cpu": "...",
  "ram_gb": 0,
  "gpu": "...",
  "vram_gb": 0,
  "disks": [],
  "network": [],
  "driver": "...",
  "cuda": "...",
  "virtualization": true,
  "status": "PASS|WARN|BLOCK"
}
```

Không sang Stage B nếu status=BLOCK.

---

## 3. Stage B — MAIN OS foundation

### Windows
1. Cài Windows 11 Pro sạch nếu là máy mới.
2. Windows Update đầy đủ.
3. Cài chipset/LAN/Wi-Fi/audio driver từ vendor.
4. Cài NVIDIA Studio/Game Ready driver phù hợp.
5. Bật BitLocker nếu hardware/TPM phù hợp.
6. Giữ Windows Defender + Firewall bật.

### WSL2
PowerShell (Admin):
```powershell
wsl --install
wsl --set-default-version 2
```

Cài Ubuntu LTS và xác nhận:
```powershell
wsl --status
wsl -l -v
```

Trong Ubuntu:
```bash
uname -a
nvidia-smi
python3 --version
```

DoD:
- Ubuntu chạy WSL2.
- `nvidia-smi` trong WSL thấy RTX 5060 Ti.
- Không cài Linux NVIDIA driver riêng bên trong WSL nếu tài liệu NVIDIA không yêu cầu; dùng driver host-supported WSL.

---

## 4. Stage C — WORKER-01 Ubuntu foundation

Cài Ubuntu LTS native.

Sau cài:
```bash
sudo apt update && sudo apt full-upgrade -y
sudo apt install -y git curl wget ca-certificates jq htop nvtop openssh-server build-essential python3 python3-venv python3-pip
sudo systemctl enable --now ssh
```

Cài NVIDIA proprietary driver bằng Ubuntu-supported path, reboot, rồi kiểm tra:
```bash
nvidia-smi
```

DoD:
- RTX 3050 được nhận đúng.
- RAM ~16GB.
- SSD ~512GB.
- SSH hoạt động trong LAN/private overlay.
- Không expose SSH ra public Internet.

---

## 5. Stage D — Network & identity

Ưu tiên private LAN + Tailscale/WireGuard-style overlay khi cần remote.

Node IDs cố định:
- `main`
- `g5-ge`

Mỗi node có:
- machine identity
- short-lived service credential
- revoke capability
- allowlisted API destinations

Không dùng cùng một admin token cho mọi node.

Kiểm tra:
```bash
ping <peer>
ssh <peer>
```

Sau này worker API chỉ bind LAN/private interface.

---

## 6. Stage E — Container/runtime baseline

### MAIN WSL2
Ưu tiên Docker Engine trong Linux hoặc Docker Desktop + WSL2 integration theo quyết định kiến trúc cuối cùng.

### G5 GE
Cài Docker Engine chính thức + compose plugin.

Health:
```bash
docker version
docker run --rm hello-world
```

Security baseline:
- không mount `/var/run/docker.sock` cho agent mặc định
- không privileged container mặc định
- không host network mặc định
- resource limits cho worker jobs

---

## 7. Stage F — Repository bootstrap

Clone private repo bằng credential riêng của developer/node.

```bash
git clone <PRIVATE_REPO_URL>
cd my-personal-AI/personal-ai
```

Không ghi PAT/token vào repo.

Tạo env:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e "./packages/drwf[dev]"
python -m pip install -r "./packages/kafka-app/requirements.txt"
cp .env.example .env
```

Secrets phải được điền thủ công hoặc qua secret broker; agent không log giá trị secret.

---

## 8. Stage G — Existing project preflight

Chạy:
```bash
python scripts/doctor.py
cd packages/drwf
python -m pytest -q
```

Expected:
- doctor không có lỗi BLOCK.
- DRWF tests pass.
- test_evidence vẫn chặn merge khi chưa có verified runner.

Nếu fail: dừng vertical slice mới, sửa baseline trước.

---

## 9. Stage H — Silver Wolf backend vertical slice

Chỉ dựng tối thiểu:
1. Core API.
2. Worker registry.
3. `/health`.
4. `/spec`.
5. `/work`.
6. job submit/cancel.
7. trace_id/run_id/job_id.
8. artifact return về MAIN.

Không dựng UI ở stage này.

Acceptance flow:
```
MAIN submit test job
→ G5 receives
→ G5 reports RUNNING
→ progress updates
→ artifact returned MAIN
→ verification runs
→ PASS/FAIL evidence stored
```

---

## 10. Stage I — Node Observability

Schema tối thiểu cho mỗi node:

```json
{
  "node_id": "g5-ge",
  "health": "healthy|degraded|offline",
  "spec": {
    "cpu": "...",
    "ram_total_gb": 16,
    "gpu": "RTX 3050 Laptop",
    "vram_total_gb": 4
  },
  "work": {
    "state": "idle|queued|running|blocked|failed",
    "job_id": null,
    "progress": 0
  },
  "resources": {
    "cpu_pct": 0,
    "ram_pct": 0,
    "gpu_pct": 0,
    "vram_pct": 0,
    "gpu_temp_c": 0,
    "disk_free_gb": 0
  }
}
```

Observability không tự schedule; scheduler chỉ consume dữ liệu này.

---

## 11. Stage J — Storage layout

### MAIN NVMe — hot
- code/workspace
- DB
- vector DB
- Docker volumes
- active models
- active artifacts/cache

### WD Black 4TB — warm/cold
- datasets
- archived models
- old artifacts
- backups
- archived traces/logs

### G5 SSD — temporary
- OS/runtime
- worker cache
- temporary job workspace
- disposable artifacts

Rule:
- Worker hoàn thành job → artifact authoritative phải sync/upload về MAIN/object store.
- Không dùng worker disk làm source of truth.

S3/MinIO chỉ bật sau khi storage-growth benchmark chứng minh cần.

---

## 12. Stage K — Security baseline

Trước khi mở tool/module ra ngoài:
- deny-by-default capability policy
- secret broker / không raw secret trong prompt
- approval gate cho action nhạy cảm
- egress restriction
- audit/security trace
- sandboxed execution
- node-to-node auth
- access token ngắn hạn
- kill switch

Red-team chỉ chạy trên localhost/lab/node được phép.

---

## 13. Stage L — Access control baseline

Tối thiểu:
- owner
- admin/operator
- member/guest
- service identity

Authorization dimension:
- role
- module entitlement
- capability
- resource scope
- context/risk

Ví dụ `stock_guest` không được có `node.*`, `shell.*`, `secrets.*`, `core.admin.*`.

Backend authorization là authority; ẩn menu UI không được coi là security.

---

## 14. Stage M — Model optimization

Chỉ benchmark sau khi backend stable:
- LiteLLM provider gateway
- Ollama/vLLM/llama.cpp theo hardware thật
- task→model policy
- quantization
- concurrency
- VRAM budget
- fallback
- gaming mode

Gaming mode:
- RTX 5060 Ti reserved cho game
- heavy AI offload/queue/cloud
- G5 nhận background jobs phù hợp

---

## 15. Stage N — Token/context optimization

Benchmark:
- retrieval-on-demand
- context pruning
- tool output trimming
- prompt compression
- repeat/dedup reduction
- agent-specific context
- token budget per role/task

Không tối ưu theo cảm giác; lưu before/after:
- token in/out
- latency
- cost
- task quality
- failure rate

---

## 16. UI/mobile gate

Chỉ bắt đầu UI Contract / Frontend / Skin Factory / Mobile khi:
- worker contract ổn
- observability schema ổn
- storage contract ổn
- security + access control có vertical slice
- model routing stable
- context/token metrics có baseline

Frontend không được trở thành source of truth.

---

## 17. Final acceptance checklist

MAIN:
- [ ] Windows 11 Pro healthy
- [ ] WSL2 Ubuntu healthy
- [ ] RTX 5060 Ti visible in WSL
- [ ] repo/tests healthy
- [ ] Core API healthy
- [ ] DB/storage healthy
- [ ] security baseline enabled

G5:
- [ ] Ubuntu healthy
- [ ] RTX 3050 visible
- [ ] SSH/private networking healthy
- [ ] worker runtime healthy
- [ ] health/spec/work endpoints healthy

Distributed:
- [ ] registration works
- [ ] job dispatch works
- [ ] progress/trace works
- [ ] artifact returns to MAIN
- [ ] worker offline does not kill MAIN
- [ ] revoked worker/token is denied

Only after all required checks pass, mark bootstrap COMPLETE.
