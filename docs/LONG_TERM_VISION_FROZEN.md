# Tầm nhìn dài hạn — đóng băng

**Trạng thái:** frozen; không thuộc phạm vi triển khai Kafka Companion Phase 0–8.  
**Phạm vi sở hữu:** một chủ sở hữu/người dùng (single-owner personal system). Đây không phải thiết kế multi-tenant, dịch vụ công cộng hay nền tảng cho nhiều người dùng.  
**Quy tắc mở lại:** chỉ mở khi companion đã qua các phase cần thiết và có nhu cầu thực tế; ghi lại lý do, chi phí và rủi ro trước khi đổi.

## Roadmap P1–P11

1. **Backend architecture core** — Core/Router/Scheduler/Worker Runtime, module/block boundaries, API contracts và source of truth.
2. **Node architecture + observability** — G5 GE Linux worker trước; Health/Spec/Work Check, trace_id/run_id/job_id, resource scheduler; có thể mở rộng node sau.
3. **Storage architecture** — hot/warm/cold data, NVMe/HDD, artifact lifecycle, backup/retention và Local/S3/MinIO abstraction; chỉ chọn object store theo growth thực.
4. **Security architecture** — sandbox, capability/policy, credential broker, approval gate, egress control, supply-chain trust, security trace và adversarial/red-team harness.
5. **Access Control & Delegation** — role, module entitlement, capability, resource scope, context/ReBAC, revoke/audit và delegated app surfaces.
6. **Model optimization** — local/cloud routing, quantization, VRAM/RAM planning, concurrency, cache, fallback và task-to-model mapping.
7. **Token/context optimization** — pruning, memory retrieval, prompt compression, dedup/repeat reduction, agent-specific context và context budget.
8. **UI Contract** — chuẩn hóa node/task/auth/permission/security state do backend phát ra.
9. **Frontend / UI Runtime** — node dashboard, health/spec/work, trace/error, approval và access-control UI.
10. **Skin Factory** — theme/components/icons/motion/sound, preview theo vùng, patch/diff, versioning và rollback.
11. **Mobile Companion** — chat/voice, monitoring, approve/reject và delegated limited surfaces; chỉ làm khi access-control + UI contract ổn định.

## Adopt → Adapt → Build

- Dùng task queue, worker API, health/metrics và object-storage SDK đã trưởng thành nếu phù hợp; chỉ tự viết scheduler policy, capability registry và contract riêng.
- Khảo sát OpenSandbox/gVisor/Kata/Firecracker patterns cho sandbox; OpenFGA/Zanzibar-style ReBAC và OPA/Casbin cho authorization/policy.
- Giữ LiteLLM làm provider gateway nếu nhu cầu routing thực tế yêu cầu; benchmark Ollama/vLLM/llama.cpp trên phần cứng trước khi chọn serving.
- Dùng framework UI và cross-platform như Flutter hoặc React Native/Expo sau khi contract ổn định.
- Trước khi nhận dependency, kiểm license, maintenance, security model, API stability, offline/local fit, Windows/Linux support, test coverage và migration/exit cost.

## Không phải mục tiêu hiện tại

P1–P11 không chặn việc xây Kafka companion cá nhân. Không mở rộng thành multi-user, không tự động cấp quyền merge, và không triển khai hạ tầng chỉ để “đón đầu” khi chưa có nhu cầu quan sát được.

## Trạng thái lần đóng băng

Roadmap này được giữ làm tầm nhìn kiến trúc dài hạn. Lộ trình đang triển khai duy nhất cho companion là **Phase 0–8** trong [KAFKA_COMPANION_DESIGN.md](KAFKA_COMPANION_DESIGN.md). Khi có xung đột về thứ tự, Phase 0–8 được ưu tiên cho công việc Kafka companion.
