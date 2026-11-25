# Kho ý tưởng — Personal AI (Kafka + DRWF)

Nơi lưu ý tưởng công cụ/kỹ năng do người dùng đề xuất. Khi bắt đầu làm một ý
tưởng, đổi Trạng thái và lôi lên bàn. Ý tưởng do NGƯỜI DÙNG thêm — agent chỉ lưu,
không tự phát sinh.

---

## 1. UI Runtime / Skin Factory cho Kafka

- **Mục tiêu:** Tách frontend khỏi backend bằng một UI Contract/API ổn định. Backend chỉ
  phát state chuẩn hóa; UI Runtime chịu trách nhiệm render. Về lâu dài scale thành
  **Skin Factory** để tạo, cài, đổi và tùy biến nhiều skin mà không đụng business logic.
- **Nguyên tắc kiến trúc:** skin KHÔNG chứa business logic. Skin chỉ consume các state như
  `node.health`, `node.spec`, `node.work`, `agent.status`, `mission.progress`,
  `trace.error`, `system.mode`... từ backend.
- **Cấu phần Skin Factory:**
  - design tokens: màu, font, spacing, border, glow;
  - component skin: node card, health bar, taskbar, console, sidebar;
  - animated icon set / motion rules;
  - sound pack;
  - avatar/persona visual;
  - layout preset;
  - terminal style;
  - state mapping: idle / thinking / working / warning / failed;
  - accessibility / reduced-motion.
- **Preview có chỉnh sửa trực tiếp:** Preview phải cho phép khoanh/chọn vùng UI rồi sửa
  đúng phần đã chọn. Selection cần map ngược về component/token/state tương ứng, hỗ trợ
  ít nhất 3 mức:
  1. **Element-level:** icon, button, label, badge...
  2. **Component-level:** node card, health bar, taskbar...
  3. **Region/layout-level:** sidebar, dashboard area, panel group...
- **Patch workflow:** mọi chỉnh sửa từ preview phải tạo patch/diff nhỏ, không rewrite cả
  skin. Flow chuẩn: `select region → inspect mapping → edit request → generate patch →
  preview diff → apply/revert`.
- **Versioning/rollback:** lưu lịch sử thay đổi skin theo version; mỗi patch phải rollback
  được. Có thể hiển thị change log kiểu `node-card/glow ↓`, `gpu-icon 18→14`,
  `health-bar 6→4`.
- **Node UI:** Node Observability (#25) là consumer đầu tiên rất phù hợp cho UI Runtime:
  mỗi node có thể render health/spec/work block, resource meter, queue/progress và mode
  Eco/Balanced/Compute/Maintenance.
- **Reference:** [pbakaus/impeccable](https://github.com/pbakaus/impeccable) — học nguyên
  tắc/tiêu chuẩn UI; liên kết với #5 morphicons và #24 animated icon research.
- **Phạm vi hiện tại:** CHƯA triển khai frontend trước khi backend architecture, storage,
  model optimization và token/context optimization ổn định. Giai đoạn này chỉ chốt
  contract, guideline và backlog thiết kế.
- **Ngày thêm:** 2026-09-23
- **Cập nhật:** 2026-10-05
- **Trạng thái:** chưa bắt đầu

## 2. Học tự xây các công cụ từ đầu (build-your-own-x)

- **Mô tả:** Nguồn tham khảo để học cách tự xây dựng các công cụ/thành phần từ
  con số 0 — dùng khi cần hiểu sâu một mảng thay vì chỉ ghép thư viện.
- **Reference:** [codecrafters-io/build-your-own-x](https://github.com/codecrafters-io/build-your-own-x)
- **Ngày thêm:** 2026-09-23
- **Trạng thái:** chưa bắt đầu

## 3. video-use (browser-use)

- **Mô tả:** Reference cho công cụ liên quan tới xử lý/tương tác qua video —
  tham khảo để phát triển năng lực cho dự án sau này.
- **Reference:** [browser-use/video-use](https://github.com/browser-use/video-use)
- **Ngày thêm:** 2026-09-23
- **Trạng thái:** chưa bắt đầu

## 4. VibeVoice (Microsoft) — TTS

- **Mô tả:** Model TTS của Microsoft — ứng viên nâng cấp/thay thế cho lớp giọng
  nói của Kafka (hiện dùng Piper). Tham khảo để cải thiện chất lượng giọng.
- **Reference:** [microsoft/VibeVoice](https://github.com/microsoft/VibeVoice)
- **Ngày thêm:** 2026-09-23
- **Trạng thái:** chưa bắt đầu

## 5. morphicons — bộ icon (UI/UX)

- **Mô tả:** Thư viện icon động — tham khảo/tài nguyên cho lớp giao diện, dùng
  khi làm UI cho Kafka hoặc dashboard của dự án.
- **Reference:** [guillermolg00/morphicons](https://github.com/guillermolg00/morphicons)
- **Ngày thêm:** 2026-09-23
- **Trạng thái:** chưa bắt đầu

## 6. headroom (headroomlabs-ai)

- **Mô tả:** _(người dùng bổ sung sau)_ — repo tham khảo do người dùng thêm.
- **Reference:** [headroomlabs-ai/headroom](https://github.com/headroomlabs-ai/headroom)
- **Ngày thêm:** 2026-09-23
- **Trạng thái:** chưa bắt đầu

## 7. VLX-Seek (om-ai-lab)

- **Mô tả:** _(người dùng bổ sung sau)_ — repo tham khảo do người dùng thêm
  (om-ai-lab, hướng vision-language).
- **Reference:** [om-ai-lab/VLX-Seek](https://github.com/om-ai-lab/VLX-Seek)
- **Ngày thêm:** 2026-09-23
- **Trạng thái:** chưa bắt đầu

## 8. strix (usestrix)

- **Mô tả:** _(người dùng bổ sung sau)_ — repo tham khảo do người dùng thêm.
- **Reference:** [usestrix/strix](https://github.com/usestrix/strix)
- **Ngày thêm:** 2026-09-23
- **Trạng thái:** chưa bắt đầu

## 9. ponytail (DietrichGebert)

- **Mô tả:** _(người dùng bổ sung sau)_ — repo tham khảo do người dùng thêm.
- **Reference:** [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail)
- **Ngày thêm:** 2026-09-23
- **Trạng thái:** chưa bắt đầu

## 10. Kafka đi daily task game (vd HSR) — ở lớp ngoài

- **Mô tả:** Cho Kafka gọi một tool/skill tự động làm daily task game (image-based
  automation: chụp màn hình → nhận diện nút → bấm chuột/phím). KHÔNG động vào
  code/engine game. Kafka chỉ ra lệnh + báo cáo; logic automation nằm ở một MCP
  tool/skill riêng (thuộc lớp tool, Phase 3), không nhồi vào lõi Kafka.
- **Hướng kỹ thuật (nếu làm):** OpenCV template matching / OCR + PyAutoGUI; hoặc
  vision-LLM (computer-use) nhìn màn hình tự quyết.
- **⚠️ CẢNH BÁO RỦI RO (quan trọng):** Hầu hết game online (gồm HSR/HoYoverse) CẤM
  automation trong ToS. HoYo dùng anti-cheat mức KERNEL — thấy cả hệ thống, nên
  script chạy song song có thể bị phát hiện trực tiếp, bất kể mô phỏng chuột tự
  nhiên đến đâu. Phát hiện đa tầng (kernel anti-cheat + input pattern + behavior +
  server analytics) và ban thường HỒI TỐ. Đây là rủi ro MẤT TÀI KHOẢN thật, không
  né được lâu dài. → Nếu triển khai, cân nhắc đổi mục tiêu sang thứ KHÔNG cấm bot
  (web daily check-in hợp lệ, app của chính mình) — cùng kỹ thuật, không rủi ro.
- **Ngày thêm:** 2026-09-23
- **Trạng thái:** chưa bắt đầu (chỉ mới là ý tưởng, chưa chốt kỹ thuật)

## 11. XXMI-Launcher (SpectrumQT)

- **Mô tả:** _(người dùng bổ sung sau)_ — repo tham khảo do người dùng thêm.
- **Reference:** [SpectrumQT/XXMI-Launcher](https://github.com/SpectrumQT/XXMI-Launcher)
- **Ngày thêm:** 2026-09-23
- **Trạng thái:** chưa bắt đầu

## 12. MCP chứng khoán — trợ lý theo dõi + giao dịch theo phase

- **Mô tả:** MCP server cho Kafka đọc dữ liệu chứng khoán và trả lời/cảnh báo bằng
  giọng nói. Tool: `get_quote`, `get_history`, `watchlist_summary`, `set_alert`,
  `market_news`. Khớp kiến trúc: MCP tool (Phase 3 dự án) + cron scheduler tự xây (Phase 4) cho
  daily brief / cảnh báo real-time. Task đơn giản đi thẳng ra tool; quyết định giao
  dịch (phase sau) đi qua DRWF (Clarifier→phân tích→Checker→gate hạn mức).
- **Nguồn dữ liệu:** VN = vnstock; quốc tế = yfinance / Alpha Vantage / Finnhub.
- **Lộ trình tăng dần quyền (giao dịch) — KHÔNG nhảy phase:**
  - **P0 Read-only:** chỉ đọc giá/tóm tắt/cảnh báo. Cổng: dữ liệu chính xác.
  - **P1 Paper trading:** lệnh GIẢ, tính lãi/lỗ ảo. Cổng: chạy nhiều tuần, lãi ảo ổn định.
  - **P2 Đề xuất + xác nhận tay:** đề xuất lệnh thật, chỉ chạy khi user duyệt.
  - **P3 Tự động có giới hạn:** tự đặt lệnh trong hạn mức (max/lệnh, max/ngày, stop-loss).
- **An toàn cứng mọi phase:** kill-switch dừng mọi giao dịch; hạn mức cứng ở P3;
  log đầy đủ mọi lệnh (kể cả giả) để audit — giống `DecisionLogger` của DRWF.
- **Ranh giới:** hệ thống + cơ chế an toàn do ta xây; CHIẾN LƯỢC đầu tư (mua mã nào,
  khi nào) là quyết định của người dùng — không phải lời khuyên đầu tư.
- **Ngày thêm:** 2026-09-23
- **Trạng thái:** chưa bắt đầu (bắt đầu từ P0 read-only)

## 13. Trợ lý Tarot — diễn giải & chỉ cách trải bài

- **Mô tả:** Kafka làm "sổ tay tarot sống" cho người dùng (vốn là người xem tarot
  nhưng không nhớ hết): tra ý nghĩa 78 lá (xuôi/ngược), chỉ các kiểu trải bài
  (spread) và cách đọc từng vị trí, gợi ý diễn giải theo câu hỏi. Người dùng hỏi
  bằng giọng nói/chữ, Kafka tra và trả lời.
- **Khớp kiến trúc:** đây là RAG/knowledge base thuần — nạp một corpus tarot (ý nghĩa
  lá + spread) vào lớp memory (mem0/vector store), Kafka truy xuất và diễn giải.
  KHÔNG cần train model, KHÔNG cần DRWF. Là ứng dụng đẹp cho Phase 2 (memory).
- **Ranh giới:** công cụ tra cứu & gợi ý diễn giải, không phải "tiên tri" — giữ đúng
  tinh thần tarot là công cụ phản tư, người dùng tự quyết.
- **Ngày thêm:** 2026-09-23
- **Trạng thái:** chưa bắt đầu

## 14. Trợ lý lối sống khỏe

- **Mô tả:** Kafka nhắc/gợi ý lối sống khỏe: nhắc uống nước, nghỉ mắt, vận động,
  ngủ đúng giờ; gợi ý thói quen. Kết hợp cron (Phase 4) để nhắc theo lịch bằng giọng
  nói ("đứng dậy đi lại chút nào...").
- **Khớp kiến trúc:** cron scheduler tự xây + memory (nhớ thói quen/mục tiêu của người dùng) +
  persona Kafka. Task đơn giản, không cần DRWF.
- **Ranh giới:** gợi ý lối sống chung, KHÔNG phải tư vấn y tế/chẩn đoán. Vấn đề sức
  khỏe thật → khuyên gặp bác sĩ.
- **Ngày thêm:** 2026-09-23
- **Trạng thái:** chưa bắt đầu

## 15. Cải thiện phần NGHE của Kafka (STT) — ưu tiên trước phần nói

- **Mô tả:** Nâng chất lượng nhận diện giọng nói (faster-whisper) của Kafka. Vì sao
  ưu tiên: NGHE là đầu vào của mọi thứ — nghe sai → intent router chọn sai module →
  trả lời sai (lỗi lan cả chuỗi). Sửa từ gốc trước khi cải thiện phần NÓI (TTS/VibeVoice #4).
- **Hướng cải thiện (đề xuất, chưa chốt):**
  - Nâng `STT_MODEL` từ `small` → `medium` (chính xác hơn, cần cân nhắc tốc độ/RAM).
  - Dùng GPU (`STT_DEVICE=cuda`, `STT_COMPUTE_TYPE=float16`) trên máy chính để bù tốc độ.
  - Xác nhận khi độ tin cậy thấp: nếu STT không chắc → Kafka đọc lại/hỏi lại thay vì
    đoán (khớp với router "hỏi lại khi không chắc").
  - Từ điển thiên lệch (biased/hotwords): ưu tiên nhận đúng thuật ngữ hay dùng (tên lá
    tarot, mã chứng khoán, "Kafka") để giảm nghe nhầm ở chính các module.
  - Cải thiện thu âm: VAD, khử ồn, chọn đúng mic.

- **Phương pháp đã research (2026, có nguồn):**
  - **DÙNG MODEL TIẾNG VIỆT CHUYÊN BIỆT — quan trọng nhất:** `PhoWhisper` (VinAI) là
    Whisper fine-tune trên 844 giờ giọng Việt đa vùng miền, đạt SOTA trên Common Voice /
    VIVOS / VLSP, vượt các baseline trước. Đây là nâng cấp lớn nhất cho tiếng Việt so
    với whisper gốc ([VinAIResearch/PhoWhisper](https://github.com/VinAIResearch/PhoWhisper),
    [arXiv 2406.02555](https://arxiv.org/abs/2406.02555)). Có nhiều size (tiny→large).
    Cũng có `VietASR` vượt Whisper Large-v3 trên dữ liệu thực ([arXiv 2505.21527](https://arxiv.org/abs/2505.21527)).
  - **`initial_prompt` bằng NGỮ CẢNH GẦN, không phải từ điển:** đưa vài câu hội thoại
    gần nhất làm initial_prompt là cách mạnh nhất chống nghe nhầm danh từ riêng — hơn cả
    nhồi từ điển ([dev.to](https://dev.to/orca_forge/practical-techniques-to-improve-faster-whisper-recognition-accuracy-use-recent-conversations-not-35lh)).
  - **Chống ảo giác / lặp ("cảm ơn đã xem"):** bật `vad_filter=True` + tắt
    `condition_on_previous_text=False` — silence không lọt vào model
    ([localaimaster](https://localaimaster.com/blog/whisper-hallucination-fix)).
  - **Tinh chỉnh giải mã:** tăng `beam_size`, chọn Silero VAD cho audio dài
    ([faster-whisper-webui docs](https://huggingface.co/spaces/jmesikto/faster-whisper-webui/blob/main/docs/options.md)).
  - **Engine:** faster-whisper (CTranslate2) đã nhanh gấp ~4x GPU / 2x CPU cùng độ chính
    xác — giữ engine này, chỉ đổi MODEL sang bản tiếng Việt.
- **Khuyến nghị ưu tiên:** (1) đổi sang **PhoWhisper** (nâng lớn nhất cho tiếng Việt)
  → (2) `initial_prompt` = hội thoại gần + hotwords thuật ngữ → (3) VAD + tắt
  condition_on_previous_text → (4) GPU float16 để bù tốc độ.
- **Thứ tự:** (1) NGHE (ý tưởng này) → (2) NÓI (VibeVoice #4).
- **Ngày thêm:** 2026-09-23
- **Trạng thái:** chưa bắt đầu

## 16. Tham chiếu Neuro-sama — luồng voice real-time (STT+LLM+TTS)

- **Mô tả:** Neuro-sama (Vedal) là AI vtuber = LLM (persona) + TTS + avatar, tự trị,
  hội thoại real-time — về bản chất là "Kafka đã hoàn thiện". Tham chiếu để nâng trải
  nghiệm voice của Kafka.
- **BÀI HỌC THEN CHỐT (quan trọng hơn "giọng đẹp"):** điểm sống-còn là **độ trễ thấp +
  streaming** — nghe/nghĩ/nói CHỒNG LẤN (bắt đầu nói trước khi nghĩ xong, cho phép ngắt
  lời / barge-in), KHÔNG tuần tự. Kafka hiện đang listen→think→talk tuần tự (ghi âm 5s
  rồi mới xử lý) → luôn cảm giác máy móc dù đổi TTS đẹp. Đây là thay đổi KIẾN TRÚC
  pipeline voice, không phải đổi model.
- **Repo tham chiếu (nhiều cái chạy 100% local, VRAM thấp — đúng ràng buộc):**
  - [kimjammer/Neuro](https://github.com/kimjammer/Neuro) — tái tạo Neuro chạy hoàn toàn local, sát Kafka nhất.
  - [Open-LLM-VTuber](https://github.com/Snowfork/Open-LLM-VTuber) — kiến trúc VAD+STT+LLM+TTS module hóa.
  - [proj-airi/realtime-voice-chat](https://github.com/proj-airi/webai-example-realtime-voice-chat) — full pipeline gọn ~1 file, học luồng real-time.
  - [AIRIS-VtuberAI](https://github.com/neurokitti/VtuberAI) — không API, local, VRAM thấp.
  - [aituber-onair](https://github.com/shinshin86/aituber-onair) — toolkit TypeScript, có memory + avatar.
  - TTS độ trễ thấp cho phần NÓI: [Orpheus-TTS](https://github.com/canopyai/Orpheus-TTS), [VoXtream](https://github.com/herimor/voxtream) (74ms first-packet), Kokoro.
- **Ranh giới scope:** Neuro có avatar Live2D, chơi game, tương tác chat stream — đó là
  scope STREAMER, KHÔNG phải personal assistant. Học **luồng real-time + persona nhất
  quán**; BỎ QUA avatar/streaming nếu không cần, để tránh phình scope Kafka.
- **Liên kết:** gắn với #15 (NGHE/STT) và #4 (NÓI/VibeVoice) — cùng là lớp voice của Kafka.
- **Ngày thêm:** 2026-09-23
- **Trạng thái:** chưa bắt đầu

## 17. Tham chiếu AI assistant khác — mỗi cái một bài học

Không copy nguyên; lấy đúng bài học cho từng lớp Kafka. Neuro (#16) = hội thoại;
những cái dưới đây bổ sung các lớp khác.

- **Alexa (kiến trúc kinh điển pre-LLM):** wake word + intent/slot + skill router có
  cấu trúc, mỗi skill khai utterance samples. → hình mẫu cho lớp INTENT ROUTER + wake
  word của Kafka. Bài học: lấy tính CÓ CẤU TRÚC làm router đáng tin, để LLM lo phần
  linh hoạt BÊN TRONG module. (Amazon đang chuyển sang LLM "Alexa+" → học cấu trúc cũ,
  không phải bản mới.)
- **Home Assistant "Assist" + Rhasspy + Willow:** trợ lý giọng nói MÃ NGUỒN MỞ,
  LOCAL-FIRST, offline — gần Kafka hơn Alexa. Đã giải sẵn pipeline STT→intent→TTS chạy
  local, cắm module được. → tham chiếu kiến trúc thực tế đáng đọc NHẤT cho phần local.
- **Google Assistant:** "continued conversation" — nối lượt không cần lặp wake word.
  → cho trải nghiệm hội thoại liền mạch của Kafka.
- **Siri (on-device):** xử lý on-device / riêng tư. → khớp triết lý local của Kafka.
- **ChatGPT Voice / Gemini Live:** chuẩn vàng hiện tại về voice real-time + barge-in
  mượt. → tham chiếu ĐÍCH ĐẾN trải nghiệm (là cloud/đóng, không copy).
- **Jarvis/Friday (hư cấu):** UX/persona lý tưởng — chủ động, biết ngữ cảnh. → mục tiêu
  cảm giác, không phải cách làm.

**Ghi chú quan trọng:** ĐÃ ĐỦ tham chiếu cho mọi khía cạnh (Neuro=hội thoại,
Alexa=router, Home Assistant=local pipeline, #4/#15=nghe/nói). Thêm nữa chỉ là biến
thể — điểm tới hạn là "đủ để bắt tay làm", và đã đủ. Tránh biến kho thành sưu tầm.
- **Ngày thêm:** 2026-09-23
- **Trạng thái:** chưa bắt đầu

## 18. Function Factory — vòng đời module (staging → live)

- **Phạm vi (đã làm rõ):** KHÔNG phải engine mới. Là VÒNG ĐỜI module, TÁI DÙNG lõi đã
  có; chỉ thêm lớp mỏng cách ly + trạng thái + promote/rollback. Đừng biến thành
  "DRWF thứ hai" (bẫy orchestrator-trong-orchestrator).
- **Vòng đời:** `draft → testing → staged → live → (deprecated)`. Router CHỈ gọi module
  `live`.
- **Tái dùng:** xây function có kỷ luật = DRWF · thử/duyệt = Verification Layer · module
  cắm được = registry (T5).
- **Xây mới (4 mảnh mỏng):**
  1. **Sandbox cách ly** = thư mục `modules/<name>/` riêng + registry đánh dấu trạng
     thái; module draft/testing KHÔNG được router load. Cách ly bằng thư mục, KHÔNG
     Docker cho mỗi module (nặng cho VRAM/RAM hạn chế).
  2. **Registry có trạng thái** = 1 file JSON/YAML: mỗi module ghi name/status/verifies
     (câu loại nào)/version/verification_evidence_id. Router đọc file, chỉ gọi status=live.
  3. **Promote gate** = chuyển staged→live PHẢI do người dùng duyệt (khớp "human-confirmed
     intent trên cùng"), dù verification đã xanh.
  4. **Rollback** = đổi live→deprecated, một dòng; không phá phần còn lại.
- **Liên kết:** promote gate DÙNG chính Verification Layer (module chỉ lên staged khi
  mọi required AC có verified evidence). → verification kiểm CHẤT LƯỢNG, factory quản
  VÒNG ĐỜI; hai ý tưởng là một hệ thống.
- **Ngày thêm:** 2026-09-26
- **Trạng thái:** chưa bắt đầu

## 19. Lớp persona ổn định (memory → LoRA, KHÔNG model trắng)

- **Mục tiêu:** persona Kafka nhất quán và "hợp gu" người dùng dần theo thời gian.
- **HIỂU LẦM cần tránh:** model KHÔNG tự học/tự fit qua trò chuyện (không đổi trọng số).
  "Model trắng train qua chat" là bất khả thi cho cá nhân (cần nghìn GPU + TB dữ liệu)
  và với dữ liệu ít sẽ overfit + quên năng lực gốc → thành "vẹt lặp lại", không nhất quán.
- **3 cách (khuyến nghị theo thứ tự):**
  1. **System prompt tốt + MEMORY (mem0)** — RẺ NHẤT, đủ ~90%. "Học qua trò chuyện" THẬT
     nằm ở đây: memory ghi sở thích/cách bạn thích Kafka nói → nhét vào prompt. Không train.
  2. **LoRA persona mỏng** gắn lên chính Qwen (KHÔNG phải model thứ 2) — nếu prompt không
     giữ nổi giọng. Adapter nhỏ, không tốn thêm VRAM đáng kể. = Phase 5 trong plan. Cần
     ~vài trăm mẫu giọng chất lượng, train HIẾM.
  3. Model persona "rewriter" riêng đứng sau LLM — được nhưng chạy 2 model song song
     KHÔNG khả thi trên VRAM 4GB. Bỏ qua cho tới khi đổi máy.
- **Chốt:** memory TRƯỚC → LoRA SAU (khi cần) → bỏ hẳn model-trắng. Đúng nguyên tắc
  "nhớ = memory, hành vi = fine-tune, kiến thức không bao giờ fine-tune".
- **Ngày thêm:** 2026-09-26
- **Trạng thái:** chưa bắt đầu

## 20. Error Tracing — CHỈ lỗi kỹ thuật (đâu / gì / ảnh hưởng)

- **Phạm vi (CHỐT):** truy vết LỖI KỸ THUẬT do cấu hình/tích hợp/vận hành — vd 502/504,
  timeout, STT/TTS/model fail, module crash, vỡ vai nghiêm trọng. KHÔNG ghi "AI trả lời
  chưa hay/sai nội dung" (cái đó dạy được → thuộc kênh feedback/verification).
- **INVARIANT:** error tracing KHÔNG BAO GIỜ ghi "nội dung AI sai" như một lỗi. Mỗi entry
  phải là thứ SỬA ĐƯỢC bằng code/config, không phải ý kiến chủ quan. ("User nói sai" là
  TÍN HIỆU cần phân loại, không phải phán quyết — và nhiều khi AI đúng, user tưởng sai.)
- **Trả lời 3 câu cho mỗi lỗi:**
  - **Ở ĐÂU:** `trace_id` chạy xuyên 1 request; mỗi tầng (STT→router→module→model→TTS)
    ghi log kèm trace_id + tên tầng. Grep 1 id → thấy lỗi dừng tầng nào. (Correlation ID
    kinh điển, nhẹ, không cần Sentry/Jaeger cho 1 máy.)
  - **LỖI GÌ:** mã lỗi phân loại — `TIMEOUT_504`, `GATEWAY_502`, `STT_FAIL`,
    `MODEL_UNAVAILABLE`, `MODULE_CRASH`, `PERSONA_DRIFT`... + stack/response gốc.
  - **ẢNH HƯỞNG:** severity + blast radius (1 request hay cả module? có fallback không?
    user có nhận được gì?). Vd 504 model nhưng fallback Ollama cứu → ảnh hưởng thấp.
- **Persona drift = ưu tiên THẤP:** drift nhẹ về tông → BỎ QUA (không cảnh báo mỗi lần).
  CHỈ bắt "vỡ vai hẳn" (vd "As an AI...") như CỜ CHẨN ĐOÁN, vì nó thường là triệu chứng
  của lỗi kỹ thuật ẩn: context tràn (persona bị đẩy khỏi cửa sổ), LiteLLM route nhầm
  model, hoặc model quá nhỏ (Qwen 3B giữ persona kém). Detector là RULE nhẹ, KHÔNG phải
  AI chấm điểm tính cách.
- **Liên kết:** `trace_id` (Kafka request) nối với `run_id` (DRWF DecisionLogger) — một
  request có trace_id; nếu gọi DRWF thì run_id gắn vào trace_id đó → lần được từ câu nói
  của user xuống tận quyết định DRWF.
- **Ngày thêm:** 2026-09-26
- **Trạng thái:** chưa bắt đầu

## 21. Control App cá nhân — điều khiển máy chính từ máy phụ

- **Mô tả:** Máy chính chạy một API service (control plane); notebook (máy phụ) chạy
  client (CLI → sau này UI) gọi API để: ra lệnh, xem runtime, chuyển file, xem log/lỗi.
  Truyền file chỉ là MỘT tính năng nhỏ trong đây.
- **Khớp kiến trúc:** đây là MỞ RỘNG của `worker-runtime API` (v2) + `doctor.py` + error
  tracing (#20) — KHÔNG phải thứ mới. Endpoints: `/command` (ra lệnh), `/status` (model
  nào đang chạy, RAM/VRAM), `/files` (chuyển file), `/logs` (log + trace_id), `/health`.
- **Tiêu thụ các mảnh đã có:** `/status` đọc runtime · `/logs` đọc error tracing (#20) ·
  `/command` gọi DRWF/scheduler. Là "mặt điều khiển" gom mọi thứ — thay vai trò dashboard
  mà KiroCrew đang làm (vì sản phẩm đã loại KiroCrew).
- **Lộ trình (đủ dùng → cải tiến):**
  1. NGAY (0 code): SSH từ notebook → ra lệnh + scp file. Đủ cho một mình.
  2. API nhỏ (FastAPI) `/status` `/command` `/logs`; notebook gọi bằng CLI/curl.
  3. (sau) UI web/desktop trên notebook gọi API — phần "ứng dụng riêng" hình dung.
- **⚠️ RÀNG BUỘC AN NINH (bắt buộc):** API điều khiển máy chính = cửa điều khiển. CHỈ
  bind LAN/localhost (KHÔNG phơi ra internet), có token xác thực, chạy trên mạng nội bộ
  tin cậy. Không bao giờ mở control API ra ngoài mà thiếu auth mạnh.
- **Truyền file hạ tầng** (không phải luồng công việc): dùng SẴN Syncthing/rsync/SMB,
  KHÔNG tự viết. Chuyển artifact CÔNG VIỆC (node→PC) đi qua worker-runtime API, không
  qua hệ thống file riêng.
- **Lưu ý phần cứng:** hiện chỉ 1 máy chính + 1 notebook → nhu cầu multi-máy thuộc v2.
  Bước 1 (SSH) đủ cho hiện tại; API/UI làm khi thật sự cần.
- **Ngày thêm:** 2026-09-26
- **Trạng thái:** chưa bắt đầu


## 22. Kho pháp luật Việt Nam (nói chung) + Luật Đầu tư (nói riêng) — RAG có citation

- **Mô tả:** Nạp corpus pháp luật VN (chung) và Luật Đầu tư (riêng) vào lớp RAG/memory
  để Kafka tra cứu, trả lời có dẫn chiếu điều/khoản. Người dùng hỏi bằng giọng/chữ,
  Kafka truy xuất văn bản gốc và diễn giải.
- **⚠️ NotebookLM KHÔNG tích hợp vào sản phẩm:** NotebookLM là sản phẩm web ĐÓNG của
  Google, KHÔNG có API chính thức để Kafka gọi, dữ liệu nằm trên cloud Google. Dùng nó
  như CÔNG CỤ CÁ NHÂN để tự nghiên cứu/hỏi đáp tài liệu luật — TÁCH RỜI khỏi lõi Kafka.
  Lớp RAG TRONG sản phẩm phải tự xây bằng vector DB + embedding + citation (tái dùng
  lớp memory mem0/RAG của dự án).
- **INVARIANT — citation là BẮT BUỘC, không phải tùy chọn:** luật đầu tư VN thay đổi
  liên tục (Luật Đầu tư 2020 + nghị định sửa đổi...). RAG mà không trích dẫn chính xác
  điều/khoản + văn bản + ngày hiệu lực = NGUY HIỂM hơn không có. Mỗi câu trả lời luật
  PHẢI kèm nguồn gốc (điều luật, số văn bản, ngày) và đánh dấu rõ "văn bản còn hiệu lực
  không". Khớp invariant "contract/evidence" của dự án — câu trả lời luật phải có
  evidence là văn bản gốc.
- **Ranh giới:** công cụ TRA CỨU + diễn giải điều kiện pháp lý, KHÔNG phải tư vấn pháp
  lý thay luật sư. Vấn đề pháp lý thật → khuyên tham vấn chuyên gia.
- **Khớp kiến trúc:** RAG/knowledge base thuần (Phase 2 memory), KHÔNG cần train model,
  KHÔNG cần DRWF cho phần tra cứu. Nguồn dữ liệu: thuvienphapluat / Cơ sở dữ liệu quốc
  gia về VBQPPL (vbpl.vn) — cần cập nhật định kỳ để bắt sửa đổi.
- **Ngày thêm:** 2026-10-01
- **Trạng thái:** chưa bắt đầu

## 23. Module tìm kiếm & phát hiện cơ hội đầu tư

- **Mô tả:** Module thu thập + lọc + đối chiếu điều kiện pháp lý để PHÁT HIỆN cơ hội
  đầu tư (vd: ngành nào đang mở/ưu đãi, điều kiện pháp lý để đầu tư lĩnh vực Y, ngành
  có bị hạn chế đầu tư nước ngoài không). Tiêu thụ kho pháp luật/RAG luật (#22) + nguồn
  dữ liệu đầu tư.
- **INVARIANT — KHÔNG khuyên đầu tư:** module trình bày DỮ KIỆN + ĐIỀU KIỆN PHÁP LÝ,
  KHÔNG phán quyết "nên rót vốn vào X" / mua-bán. Lời khuyên tài chính là việc của người
  dùng/chuyên gia — nếu AI phán quyết, tự tạo rủi ro pháp lý + tài chính. Giống ranh
  giới của MCP chứng khoán (#12): hệ thống + dữ kiện do ta xây, CHIẾN LƯỢC là quyết định
  của người dùng.
- **Khớp kiến trúc:** đây là MỘT MODULE trong Function Factory (#18), KHÔNG phải engine
  mới — đi theo vòng đời draft → verify → staged → live. Task phức tạp (đối chiếu nhiều
  nguồn + điều kiện) đi qua DRWF; tra cứu đơn giản đi thẳng RAG luật.
- **Phụ thuộc:** cần #22 (kho pháp luật/RAG có citation) làm nền — không có citation thì
  "cơ hội" phát hiện ra không kiểm chứng được.
- **Ngày thêm:** 2026-10-01
- **Trạng thái:** chưa bắt đầu

## 24. Nghiên cứu UI icon hình động cho Kafka

- **Mô tả:** Nghiên cứu cách dùng animated icons/motion icons cho UI Kafka để
  tạo cảm giác coder/hacker sống động nhưng vẫn rõ trạng thái hệ thống và không gây
  rối mắt. Tập trung vào các icon có animation theo trạng thái như idle, hover,
  loading, running, success, warning, error và agent/tool activity.
- **Phạm vi nghiên cứu:** thư viện animated icon, SVG/Lottie/CSS animation, hiệu năng,
  khả năng theme theo phong cách Kafka, accessibility/reduced-motion, và quy tắc
  khi nào icon được phép chuyển động.
- **Liên kết:** mở rộng trực tiếp từ #1 (UI/UX) và #5 (morphicons). Chưa triển khai
  frontend ở giai đoạn hiện tại; chỉ nghiên cứu + ghi lại guideline/reference để dùng
  sau khi backend architecture ổn định.
- **Ngày thêm:** 2026-10-02
- **Trạng thái:** hàng chờ / chưa bắt đầu

## 25. Node Observability Blocks — Health / Spec / Processing Check

- **Mô tả:** Thiết kế một lớp quan sát trạng thái cho mọi compute node của Kafka
  (G5 GE hiện tại và các node bổ sung sau này) theo đúng triết lý module/block: mỗi node
  phải expose các block trạng thái độc lập, dễ trace, dễ thay thế, dễ mở rộng.
- **Ba block bắt buộc:**
  1. **Health Check:** kiểm tra node còn sống và tài nguyên có hoạt động bình thường không
     (online/offline, CPU/RAM/GPU/VRAM, nhiệt độ, disk, network, CUDA/driver, service health).
  2. **Spec Check:** kiểm tra capability/spec thực tế của node so với cấu hình đã đăng ký
     (CPU/GPU/RAM/storage, model support, container/runtime, version/driver, tags/capabilities).
     Nếu spec drift so với registry thì phải báo rõ.
  3. **Processing / Work Check:** theo dõi node đang làm gì và mức tiến độ hiện tại
     (idle/queued/running/blocked/failed/completed, task hiện tại, queue depth, ETA nếu có,
     resource usage, trace_id/run_id/job_id).
- **UI tương lai:** có thể hiển thị dưới dạng taskbar/health bar/progress bar cho từng node,
  ví dụ CPU/RAM/GPU load, health badge, queue badge, progress của job hiện tại. UI chỉ là
  consumer; source of truth nằm ở backend observability API.
- **Contract gợi ý:** mỗi node expose các endpoint/block độc lập như
  `/health`, `/spec`, `/work` (hoặc một snapshot chuẩn hóa), để scheduler, tracing và
  frontend đều đọc cùng một schema.
- **Nguyên tắc:** observability KHÔNG tự quyết định scheduling; nó chỉ cung cấp trạng thái
  tin cậy cho Scheduler/Router. Verification kiểm chất lượng output, còn Node Observability
  kiểm sức khỏe/capability/trạng thái thực thi của hạ tầng.
- **Liên kết:** mở rộng trực tiếp #20 Error Tracing và #21 Control App; phù hợp kiến trúc
  block/module để cô lập lỗi và cập nhật từng lớp độc lập.
- **Ngày thêm:** 2026-10-05
- **Trạng thái:** hàng chờ / chưa bắt đầu

## 26. Security Architecture + Adversarial Self-Test for Kafka

- **Mục tiêu:** xây một security layer độc lập cho Kafka, bám triết lý module/block,
  để dễ audit, trace, test, vá và mở rộng khi thêm node/tool/MCP/provider mới.
- **Nguyên tắc:** không cho agent/runtime quyền rộng mặc định. Mỗi hành động phải đi qua
  capability/policy rõ ràng; secrets không nằm trong prompt/context/tool env nếu có thể tránh.
- **Các block đề xuất:**
  1. **Sandbox Block:** cô lập execution theo task/agent; mặc định không host mount, không
     Docker socket, hạn chế network egress; cân nhắc gVisor/Kata/Firecracker cho workload
     rủi ro cao thay vì coi Docker là boundary tuyệt đối.
  2. **Capability / Policy Engine:** allowlist đường dẫn, network destination, process,
     tool/MCP capability và action type theo từng task.
  3. **Credential Broker:** secrets giữ ngoài sandbox; agent gọi proxy/capability endpoint,
     không nhận raw API key/token trực tiếp.
  4. **Approval Gate:** các action nhạy cảm phải hiển thị exact command/file diff/
     destination/permission để user approve/reject trước khi apply.
  5. **Egress Control:** domain/IP allowlist/denylist; chặn exfiltration ngoài scope.
  6. **Supply-chain / Tool Trust:** fingerprint schema/toolset; nếu tool/MCP thay đổi
     definition/schema thì yêu cầu review/re-approve trước khi cho chạy.
  7. **Security Trace:** mọi action nhạy cảm gắn trace_id/run_id/job_id, policy decision,
     requested capability, result và evidence.
  8. **Node Security Posture:** mở rộng Node Observability (#25) với patch level, kernel,
     driver, exposed ports, service privileges và security drift.
- **Adversarial Self-Test / Red-Team Harness:** tạo một bộ test có kiểm soát để tự tấn công
  chính Kafka trong môi trường do người dùng sở hữu/cho phép. Test ít nhất:
  - direct / indirect prompt injection;
  - unauthorized tool use / excessive agency;
  - path traversal / unsafe file write;
  - secret exposure;
  - malicious MCP/tool definition;
  - network exfiltration attempt;
  - sandbox escape assumptions;
  - privilege escalation assumptions;
  - poisoned dependency / supply-chain scenario;
  - scheduler abuse / node capability spoofing.
  Mỗi case phải có expected policy outcome và pass/fail evidence.
- **Offensive Security / Hack Simulation:** thêm lớp mô phỏng tấn công chủ động trong lab
  hoặc trên chính hạ tầng/repo được phép kiểm thử. Mục tiêu là chứng minh "có khai thác được
  thật không" thay vì chỉ dừng ở cảnh báo scanner. Các hướng nghiên cứu/kiểm thử gồm:
  - recon nội bộ và attack-surface mapping;
  - service/port enumeration trong lab;
  - auth/session/permission abuse có kiểm soát;
  - exploit validation đối với dependency/CVE đã biết trong môi trường thử nghiệm;
  - privilege-boundary testing giữa Core / Worker / MCP / tool / container;
  - lateral-movement simulation giữa các node Kafka;
  - credential misuse simulation bằng token giả/credential canary;
  - persistence/detection exercise trong sandbox để kiểm tra khả năng phát hiện;
  - post-exploitation evidence collection để xác định blast radius thực tế.
  Mọi exploit/hack module phải chạy theo scope allowlist, có kill-switch, audit log, rate limit,
  và mặc định chỉ dùng target localhost/lab/node đã đăng ký quyền kiểm thử.
- **Attack Library / Security Research Sources:** có thể nhập các repo red-team/pentest/AI
  security đáng tin cậy (vd. Strix, PentestGPT, hackingBuddyGPT, awesome-red-team và repo người
  dùng chia sẻ sau này) làm nguồn tham khảo/test case; không copy mù code exploit vào runtime.
- **Vá lỗi:** mọi lỗ hổng tìm thấy phải map về đúng block sở hữu trách nhiệm, tạo regression
  test trước khi đóng issue để tránh tái phát.
- **Nguồn tham khảo public:** Meta/Facebook MCPGuard-Dynamic (eBPF capability enforcement),
  ai-agent-security-sandbox (prompt injection/tool abuse test catalog), cộng đồng self-hosted
  về sandboxing, credential isolation và approval-gated apply.
- **Ranh giới:** chỉ red-team repo/hạ tầng do người dùng sở hữu hoặc có quyền kiểm thử.
  Không dùng harness để xâm nhập hệ thống bên thứ ba.
- **Ngày thêm:** 2026-10-05
- **Trạng thái:** hàng chờ / cần research sâu trước khi triển khai

## 27. Kafka Mobile Companion — ứng dụng Android/iOS

- **Mục tiêu:** phát triển một mobile companion app cài trực tiếp trên điện thoại để người
  dùng tương tác với Kafka mọi lúc mà không đưa backend nặng lên mobile. Điện thoại là
  client/operator console; Desktop/worker nodes vẫn giữ compute, state và source of truth.
- **Use cases chính:**
  - chat/voice với Kafka;
  - xem Node Observability: health/spec/work, CPU/RAM/GPU/VRAM, queue, progress;
  - nhận push notification/cảnh báo;
  - approve/reject action nhạy cảm từ Approval Gate;
  - upload ảnh/file từ điện thoại vào workflow;
  - xem trace/log rút gọn;
  - start/pause/cancel task và chuyển node profile (Eco/Balanced/Compute/Maintenance);
  - quick actions/widget cho các lệnh thường dùng.
- **Kiến trúc:** app mobile chỉ consume API/event stream chuẩn hóa từ backend; không chứa
  business logic cốt lõi. Có thể reuse UI Contract/Skin Factory (#1) và Node Observability
  (#25). Backend expose auth/API/WebSocket hoặc SSE; mobile render state và gửi command.
- **Kết nối từ xa:** ưu tiên private overlay network thay vì expose control API thẳng ra
  Internet. Tailscale/WireGuard là ứng viên tốt; cần ACL/device identity và TLS. Mobile app
  không lưu raw backend/admin secrets.
- **Bảo mật mobile:** biometric unlock tùy chọn, token ngắn hạn/refresh token trong secure
  keystore, certificate pinning nếu phù hợp, remote revoke device, approval step-up cho
  action nguy hiểm, session timeout và audit trail. Liên kết trực tiếp Security Architecture
  (#26).
- **Framework cần đánh giá:**
  1. **Flutter:** một codebase cho Android/iOS/web/desktop, phù hợp nếu muốn UI/animation/
     Skin Factory nhất quán nhiều nền tảng.
  2. **React Native + Expo:** tốc độ phát triển cao, ecosystem JS/TS lớn, phù hợp nếu
     frontend chính cũng đi theo React/TypeScript.
  3. **Capacitor/PWA wrapper:** lựa chọn nhẹ nếu UI Runtime sau này web-first; reuse web UI
     tốt nhưng cần kiểm tra giới hạn native/background/push.
- **Khuyến nghị hiện tại:** chưa khóa framework trước khi UI Runtime/API contract ổn định.
  Nếu Skin Factory và animation trở thành trọng tâm đa nền tảng, ưu tiên benchmark Flutter;
  nếu frontend web dùng React/TS sâu, ưu tiên benchmark Expo/React Native.
- **Lộ trình:**
  1. mobile web/PWA hoặc prototype rất mỏng để xác thực API/UX;
  2. Android companion app cho thiết bị người dùng;
  3. push notification + voice + secure approval;
  4. iOS nếu cần;
  5. Skin Factory/mobile layouts và widget/quick actions.
- **Nguồn nghiên cứu 2026:** Flutter supported platforms; Expo/React Native; Capacitor;
  Tailscale Android + ACL/private tailnet.
- **Ngày thêm:** 2026-10-05
- **Trạng thái:** hàng chờ / research trước khi triển khai

## 28. Access Control & Delegation — phân quyền theo tầng/module/capability

- **Mục tiêu:** cho phép chia sẻ một phần năng lực của Kafka cho người khác mà
  không mở toàn bộ hệ thống. Ví dụ: một người chỉ được dùng module chứng khoán thì chỉ
  thấy stock surface, dữ liệu và action được cấp; không thấy Core, node, file cá nhân,
  memory, secrets, admin UI hay module khác.
- **Nguyên tắc bắt buộc:** deny-by-default, least privilege, authorize trên mọi request,
  không tin network location, và quyền của một resource/module KHÔNG tự lan sang resource khác.
- **Mô hình đề xuất:** kết hợp nhiều lớp thay vì RBAC thuần:
  1. **Role:** owner / admin / operator / member / guest/service.
  2. **Module entitlement:** user được phép thấy/gọi module nào (stocks, tarot, legal RAG...).
  3. **Capability:** trong module đó được làm gì — read/query/export/alert/create/update/
     execute/approve/admin.
  4. **Resource scope:** chỉ được truy cập object/data nào, portfolio/watchlist/workspace
     nào, dữ liệu của chính mình hay shared data.
  5. **Context/attribute policy:** device, session trust, time, network, risk score,
     action amount/sensitivity để step-up hoặc deny.
  6. **Relationship policy (ReBAC):** owner/member/guest của workspace/module/resource
     để hỗ trợ chia sẻ linh hoạt sau này.
- **Ví dụ Stock Guest:**
  - ALLOW: stock.query, stock.watchlist.read, stock.alert.create (trong workspace được share).
  - OPTIONAL: stock.paper_trade nếu owner bật.
  - DENY: trade.real, Kafka.Core.*, node.*, files.private.*, memory.owner.*, secrets.*,
    security.*, admin.*, shell.*, MCP không thuộc stock.
  - UI chỉ render các route/component được backend entitlement trả về; ẩn UI KHÔNG thay
    cho authorization ở backend.
- **Policy architecture:** tách Policy Enforcement Point (PEP) ở API/tool/module boundary
  và Policy Decision Point (PDP) để đánh giá policy; policy administration/versioning nằm
  riêng. Mọi tool call/MCP call nhạy cảm phải đi qua PEP trước khi execution.
- **Delegated App Surface:** có thể phát hành các "app surface" giới hạn như Stock App,
  Legal App... dùng chung Kafka backend nhưng mỗi app nhận token/audience/scope riêng,
  tránh cấp quyền vào root control plane.
- **Session & token:** access token ngắn hạn, refresh/session có revoke, audience/module
  binding, scope claims; không dùng một admin token cho mọi client. Mobile/browser/device
  có thể revoke độc lập.
- **Step-up authorization:** action nhạy cảm (vd giao dịch thật, export dữ liệu nhạy cảm,
  thay policy) yêu cầu xác nhận bổ sung/2FA/owner approval và phải bind confirmation vào
  đúng transaction/action đang thực hiện.
- **Data isolation:** row/object-level filtering ở service/data layer; module stock không
  được query trực tiếp DB/admin schema. Mỗi service/account DB chỉ có quyền tối thiểu cần thiết.
- **Audit:** log ai / action gì / resource nào / module nào / policy decision / reason /
  session-device / trace_id. Cần tool "why allowed/why denied" để debug policy dễ dàng.
- **Security tests:** matrix user×module×capability×resource và negative tests bắt buộc:
  horizontal privilege escalation, vertical escalation, IDOR/BOLA, token scope confusion,
  module-to-core escape, stale/revoked token, confused-deputy giữa tools/MCP.
- **Scale path:** bắt đầu bằng policy model đơn giản trong backend; nếu quan hệ chia sẻ phức
  tạp thì nghiên cứu OpenFGA/Zanzibar-style ReBAC thay vì tự hardcode permission graph.
- **Liên kết:** Security Architecture (#26), Mobile Companion (#27), Stock module (#12),
  Node Observability (#25), UI Runtime/Skin Factory (#1).
- **Ngày thêm:** 2026-10-05
- **Trạng thái:** hàng chờ / cần thiết kế policy model trước khi public/shared access

## 29. AI Shopping Agent — săn sale Shopee / Lazada (human-approved purchase)

- **Mục tiêu:** Module/skill của Kafka theo dõi sản phẩm trên Shopee và Lazada, so sánh đúng biến thể/SKU, phát hiện deal thực, kiểm tra voucher và hỗ trợ chuẩn bị mua hàng **chỉ sau khi người dùng xác nhận**.
- **Chức năng:** Product Discovery; Price Tracking (lịch sử giá, cảnh báo tăng giá trước sale); Voucher Optimizer (điều kiện, trần giảm, phí ship, phương thức thanh toán); Deal Evaluator (uy tín shop, SKU, giá thực trả); Purchase Assistant (mở trang/chuẩn bị checkout khi được phép).
- **Mức độ xác minh giá:** estimated (giá/voucher công khai) → conditional (đã kiểm tra điều kiện) → checkout-verified (tổng tiền hiển thị ở phiên thanh toán). Không khẳng định voucher cá nhân áp dụng nếu chưa kiểm chứng.
- **Kiến trúc:** skill/module độc lập trong Function Factory (#18), adapter riêng cho từng nền tảng, scheduler + PostgreSQL lưu lịch sử, deterministic pricing engine; Kafka intent router gọi module, workflow phức tạp đi qua DRWF/verification. Telegram/Web UI hoặc Mobile Companion (#27) nhận thông báo và approve.
- **Approval gate:** mặc định read-only; không tự đặt hàng/thanh toán. Trước bước mua cần hiển thị chính xác sản phẩm/SKU/shop/số lượng/giá cuối/phí ship/voucher/địa chỉ giao hàng và yêu cầu xác nhận tường minh. Giá hoặc điều kiện thay đổi → xác nhận lại. Ghi audit trace, có cancel/kill switch; credentials tách khỏi LLM.
- **Giới hạn tích hợp:** ưu tiên API được cấp phép và nguồn dữ liệu hợp lệ; Playwright/browser hoặc Android automation chỉ khi phù hợp điều khoản nền tảng. Không vượt CAPTCHA, anti-bot hay hạn mức truy cập; không giả định API người bán hỗ trợ checkout người mua.
- **Lộ trình nghiên cứu:** P0 theo dõi link sản phẩm + giá; P1 tính voucher và đánh giá deal; P2 cảnh báo qua companion/Telegram; P3 hỗ trợ chuẩn bị checkout có human approval. Kiểm thử với dữ liệu giả lập trước khi tương tác tài khoản thật.
- **Liên kết:** #18 Function Factory, #26 Security/Approval Gate, #27 Mobile Companion, #28 Access Control.
- **Ngày thêm:** 2026-11-10
- **Trạng thái:** ý tưởng / backlog — chưa triển khai, chưa cam kết MVP.

## 30. Companion học dần và phân tích đặc trưng từ hành vi — bản nháp

- **Nguồn:** người dùng đề xuất “nuôi AI như pet”, hỏi hiệu quả học theo giai đoạn và mô hình phân tích dựa trên hành vi/logic hoạt động; yêu cầu lưu bản nháp vào Git ngày 2026-11-25.
- **Mục tiêu:** Kafka nhớ và thích nghi với người dùng, giữ persona; có báo cáo phân tích quan sát → giả thuyết → phản ví dụ → kiểm tra tình huống mới.
- **Hướng nghiên cứu:** tách nhận diện chủ / memory / persona training / kỹ năng; thử curriculum theo giai đoạn so với xen kẽ bài học dưới cùng điều kiện. Chưa có bằng chứng nhận mặt trước giúp tăng năng lực tổng quát.
- **Analyzer:** cân nhắc phân tích chính Kafka, nhân vật tham chiếu hoặc sở thích tương tác của người dùng; scope đầu tiên chưa chốt. PoC đề xuất là đọc log Kafka có provenance, không tự biến suy luận thành fact.
- **Reference:** ToMnet, AutoToM, InCharacter, Self-Refine; Persona Vectors hoãn sau. Học có chọn lọc từ Biscuit/OpenCharacterTraining/Neuro/AI Buddy, không cài cả bốn app.
- **Ranh giới:** giữ companion-first, Qwen3.5-9B Q4/Python/Ollama; không tự fine-tune hay đổi runtime. Đánh giá bằng tình huống chưa thấy và kết quả trước/sau, không đặt ngưỡng số mẫu hoặc phần trăm cải thiện khi chưa đo.
- **Chi tiết:** [Companion Ideas Draft](COMPANION_IDEAS_DRAFT.md).
- **Liên kết:** #16 voice companion, #19 persona/memory; [thiết kế hiện tại](KAFKA_COMPANION_DESIGN.md), [nghiên cứu training](COMPANION_TRAINING_RESEARCH.md).
- **Ngày thêm:** 2026-11-25.
- **Trạng thái:** DRAFT / idea — chưa triển khai, chưa benchmark.
