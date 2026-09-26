# Kho tối ưu Local AI — Personal AI (Kafka + DRWF)

Tổng hợp phương pháp tối ưu chạy LLM local, từ kiến thức nền + research online
(GitHub, blog kỹ thuật, arXiv, cộng đồng r/LocalLLaMA), 2026-09-23. Có link nguồn.

**Nguyên tắc số 1: ĐO trước, tối ưu sau.** Lấy baseline (token/s, latency, RAM/VRAM)
trước khi áp bất kỳ kỹ thuật nào. DRWF đã có `DecisionLogger` ghi model/tokens/cost
— dùng làm nền đo. Thứ tự ROI đúng: **quantization (VRAM) → serving engine
(throughput) → speculative decoding (latency) → deployment/routing (cost)**
([dev.to](https://dev.to/damasosanoja/llm-inference-optimization-techniques-that-actually-reduce-latency-and-cost-3fjg),
[runpod](https://www.runpod.io/blog/llm-inference-optimization-techniques-reduce-latency-cost)).

---

## 1. Quantization (giảm VRAM — ưu tiên cao nhất)

- **Q4_K_M là điểm ngọt**: ~3.3% mất chất lượng, giảm ~75% dung lượng
  ([starmorph](https://blog.starmorph.com/blog/apple-silicon-llm-inference-optimization-guide)).
- **GGUF là mặc định nên dùng**: chạy CPU + NVIDIA/AMD + Apple Silicon, là format của
  Ollama/LM Studio/llama.cpp ([localaimaster](https://localaimaster.com/blog/quantization-explained)).
- **Unsloth Dynamic 2.0 GGUF**: lượng tử hóa từng layer thông minh (mỗi layer một
  kiểu), chất lượng tốt hơn quant đều tay ở cùng dung lượng
  ([Unsloth](https://unsloth.ai/blog/dynamic-v2),
  [Spheron](https://www.spheron.network/blog/gguf-dynamic-quantization-gpu-cloud/)).
- **AWQ vs GPTQ vs GGUF**: AWQ nhỉnh hơn GPTQ chút ở 4-bit; nhưng dùng GGUF trừ khi
  có lý do cụ thể ([lyceum](https://lyceum.technology/magazine/gguf-vs-gptq-vs-awq-quantization/)).
- **CẢNH BÁO quan trọng — kernel > format**: cùng AWQ, chạy sai kernel 68 tok/s,
  chạy kernel Marlin đúng 741 tok/s — chênh ~10x. Chọn kernel/engine quan trọng
  không kém chọn format ([substack](https://substack.com/redirect/ee8d7287-f336-4508-a037-018c02ddb883)).

## 2. Serving engine (throughput)

- **CUDA: mục tiêu số 1 là NHÉT TOÀN BỘ model vào VRAM** — chọn quant vừa VRAM rồi
  set `--n-gpu-layers` = full. Mọi thứ khác là tinh chỉnh
  ([localaimaster CUDA](https://localaimaster.com/blog/cuda-optimization-local-llms)).
- **Apple Silicon: Ollama 0.19+ backend MLX** — decode nhanh hơn ~93%, zero config;
  llama.cpp cho model <14B ([starmorph](https://blog.starmorph.com/blog/apple-silicon-llm-inference-optimization-guide)).
- **vLLM cho batching/throughput**; llama.cpp cho linh hoạt phần cứng.
  W4A16 tốt cho synchronous; W8A8 tốt cho continuous batching
  ([arXiv 2411.02355](https://arxiv.org/html/2411.02355v3)).

## 3. Tinh chỉnh Ollama (khớp dự án — Kafka đang dùng Ollama)

- `OLLAMA_KV_CACHE_TYPE=q8_0` — lượng tử hóa KV cache, tiết kiệm VRAM cho context dài.
- `OLLAMA_KEEP_ALIVE` — giữ model nạp sẵn, tránh swap lại mỗi request.
- `OLLAMA_NUM_PARALLEL` / `OLLAMA_MAX_LOADED_MODELS` — tăng concurrency (quan trọng
  khi DRWF gọi nhiều role).
- Xác nhận full GPU offload thay vì CPU/GPU split
  ([markaicode RTX](https://markaicode.com/howto/how-to-optimize-rtx-5090-for-llms/),
  [blog.peddals KV cache](https://blog.peddals.com/en/ollama-vram-fine-tune-with-kv-cache/)).
- Guide quản lý RAM cho Ollama:
  [Ollama_Tuning_Guide](https://github.com/jameschrisa/Ollama_Tuning_Guide/blob/main/docs/ram-management.md).

## 4. KV cache & context (cho trợ lý hội thoại như Kafka)

- **Prefix caching**: system prompt persona của Kafka không tính lại mỗi lượt — giảm
  latency rõ rệt.
- **KV cache quantization** (q8_0): giữ context dài trong VRAM hẹp.
- **Kỹ thuật KVMem / cửa sổ KV**: lịch sử cũ để ở RAM thường, GPU chỉ nạp cửa sổ cần
  — chạy được context 256K trên 16GB, decode ~30-40 tok/s
  ([llama.cpp discussion #28894](https://github.com/ggml-org/llama.cpp/discussions/28894)).

## 5. Speculative decoding (giảm latency — tối ưu MUỘN)

- Model nhỏ "đoán" nhiều token, model lớn xác nhận → nhanh 20-50%, KHÔNG đổi phân bố
  output ([glukhov](https://glukhov.org/llm-performance/optimization/speculative-decoding/),
  [arXiv 2508.08192](https://arxiv.org/html/2508.08192v1)).
- Chỉ đụng tới khi đã đo được bottleneck ở khâu decode.

## 6. MoE + lazy loading (chạy model rất lớn trên máy nhỏ)

- Model MoE chỉ kích hoạt một phần expert → tận dụng: giữ phần chung (~4-5GB) trong
  VRAM, expert nạp lười. Có người chạy Qwen3-Coder 80B trên RTX 3070Ti 8GB (~1.2 tok/s
  — chậm nhưng chạy được) ([jangwook](https://jangwook.net/en/blog/en/qwen3-coder-8gb-vram/)).
- Bài học ngược: **disk offloading ngây thơ = thảm họa** (1 token / 255s). Phải lazy-load
  có chọn lọc theo cấu trúc MoE, không offload cả model ra disk.

## 7. Kiến trúc (khớp plan dự án)

- **Per-role routing + fallback (LiteLLM)** — role rẻ (Clarifier) dùng model nhỏ; role
  khó (Header/Checker) dùng model lớn. Đây là Phase 1 trong plan.
- **RAG chọn lọc thay vì nhồi cả lịch sử** — ít token vào = nhanh + rẻ.
- **Structured output (pydantic)** — DRWF đã dùng; ép output ngắn, đỡ token.

---

## Tham khảo tổng hợp
- LLM Inference Optimization (ROI order): [dev.to](https://dev.to/damasosanoja/llm-inference-optimization-techniques-that-actually-reduce-latency-and-cost-3fjg) · [runpod](https://www.runpod.io/blog/llm-inference-optimization-techniques-reduce-latency-cost)
- Quant benchmark cộng đồng (Qwen3 MoE): [gist ubergarm](https://gist.github.com/ubergarm/0f9663fd56fc181a00ec9f634635eb38)
- So sánh quant llama.cpp (arXiv): [2601.14277](https://arxiv.org/html/2601.14277v1)
- Local-first llama.cpp guide (M-series): [gist adamteale](https://gist.github.com/adamteale/a41343fdaa5dea1e88931277d6d17908)
