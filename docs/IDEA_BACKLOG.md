# Kho ý tưởng — Personal AI (Kafka + DRWF)

Nơi lưu ý tưởng công cụ/kỹ năng do người dùng đề xuất. Khi bắt đầu làm một ý
tưởng, đổi Trạng thái và lôi lên bàn. Ý tưởng do NGƯỜI DÙNG thêm — agent chỉ lưu,
không tự phát sinh.

---

## 1. Công cụ / kỹ năng thiết kế UI/UX

- **Mô tả:** Xây dựng cho hệ thống một năng lực (skill/công cụ) về thiết kế UI/UX
  — để sau này trợ lý có thể hỗ trợ hoặc tự tạo giao diện có chất lượng thiết kế tốt.
- **Reference:** [pbakaus/impeccable](https://github.com/pbakaus/impeccable) — học
  nguyên tắc / tiêu chuẩn thiết kế UI.
- **Ngày thêm:** 2026-09-23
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

## 24. [APPROVED] Multi-provider / LiteLLM integration

- **Mô tả:** Chuẩn hóa model/provider theo kiến trúc local-first: `Provider Interface`
  có hai adapter độc lập — `Direct Local Adapter -> Ollama` và `LiteLLM Adapter` cho
  external providers. LiteLLM/multi-provider là enhancement, KHÔNG phải dependency.
- **Source of truth:** `docs/architecture/MODEL_PROVIDER_STRATEGY.md`.
- **Command Code:** CLI development tool, specialized coding executor, và optional
  runtime Provider API là ba vai trò khác nhau; không trao top-level orchestration cho
  Command Code.
- **Budget đã chốt:** ChatGPT Plus/Codex $20 + Command Code GOAT $10 + LiteLLM OSS $0
  = **$30/tháng cố định**. Chưa mua PAYG; chỉ thêm theo usage/rolling-cap thực tế.
- **Phase:** Phase 1. Thứ tự bắt buộc: Provider Interface → Direct Local Adapter → test
  LiteLLM-off → LiteLLM Adapter → external provider/routing/telemetry.
- **Ngày thêm:** 2026-10-01
- **Trạng thái:** APPROVED

## 25. Hệ thống giám sát nhà — kết nối toàn bộ camera

- **Mục tiêu:** Kết nối toàn bộ camera thuộc nhà/người dùng sở hữu vào một lớp giám sát
  thống nhất để Kafka có thể xem trạng thái, nhận sự kiện và trả lời các câu hỏi như
  "camera cửa chính có gì bất thường?" hoặc "từ 22:00 đến giờ có chuyển động không?".
- **Phạm vi ban đầu:** đọc luồng camera / snapshot, camera registry, trạng thái online,
  motion/event detection, timeline sự kiện, cảnh báo và truy vấn lại đoạn liên quan.
  Không cần cho LLM xem video 24/7; detector/rule nhẹ lọc sự kiện trước, chỉ gửi frame/
  clip liên quan sang vision model khi thật sự cần.
- **Kiến trúc đề xuất:** `Camera adapters (RTSP/ONVIF/vendor API) -> local camera hub/NVR
  -> event bus -> Kafka module`. Kafka là lớp hội thoại/orchestration; việc ingest,
  recording, retention và camera health nằm ở service giám sát riêng, không nhồi vào lõi.
- **Local-first / privacy:** ưu tiên xử lý và lưu footage trong LAN/NAS/PC tại nhà. Video
  thô không tự động gửi cloud. Nếu dùng vision model cloud phải là đường optional,
  policy-controlled và chỉ gửi dữ liệu tối thiểu cần thiết.
- **An ninh bắt buộc:** camera đặt trên VLAN/subnet riêng nếu có thể; không public RTSP/
  ONVIF/NVR ra Internet; credential lưu trong secret store, không ghi plaintext vào repo;
  remote access đi qua VPN/Tailscale/WireGuard hoặc control plane có auth mạnh.
- **Ranh giới riêng tư:** mục tiêu là giám sát tài sản/không gian của chính người dùng.
  Không bật nhận diện khuôn mặt/định danh người mặc định; các tính năng nhận diện cá nhân,
  nếu sau này cần, phải là module opt-in riêng với retention/audit/consent rõ ràng.
- **Khớp kiến trúc:** module ngoại vi trong Function Factory (#18), dùng Error Tracing
  (#20) cho camera offline/stream fail và có thể hiển thị qua Control App (#21).
- **Lộ trình:** P0 camera registry + live/snapshot -> P1 motion/event + notification ->
  P2 local vision event classification -> P3 natural-language search/timeline summary.
- **Ngày thêm:** 2026-10-01
- **Trạng thái:** chưa bắt đầu

## 26. Traffic & Road Event Intelligence — giao thông + sự kiện ảnh hưởng tuyến đường

- **Mục tiêu:** Kafka hiểu tình trạng di chuyển thực tế chứ không chỉ ETA/tắc đường: biết
  trên các cung đường thường đi có sự kiện nào có thể làm thay đổi giao thông như lễ hội,
  concert, cosplay event, hội chợ, thi đấu, cấm/đóng đường, sửa chữa, công trình, tai nạn,
  tụ tập đông người hoặc thay đổi tổ chức giao thông.
- **Dữ liệu giao thông:** traffic/map API cho congestion, ETA, incident, road closure,
  route alternatives và historical travel time. Kafka theo dõi một số route/profile quen
  thuộc thay vì quét toàn thành phố liên tục.
- **Event intelligence layer:** thu thập thông tin công khai từ website cơ quan/đơn vị tổ
  chức, báo chí, trang sự kiện, Facebook/public social posts và các mạng xã hội khác khi
  điều khoản/API cho phép. Không dựa duy nhất vào social vì post có thể sai/cũ; mỗi event
  cần lưu `source`, thời gian đăng, thời gian diễn ra, địa điểm, confidence và trạng thái
  xác minh.
- **Data fusion:** chuẩn hóa mọi nguồn thành `RoadEvent {type, title, location/geo,
  start_time, end_time, affected_roads, source, confidence}` rồi spatial-match với route
  hiện tại. Ví dụ event cách route 100 m nhưng dự kiến 20.000 người vẫn có thể tăng
  traffic dù không cấm đúng con đường đó.
- **Nguồn authority ưu tiên:** thông báo chính thức về cấm đường/xây dựng/điều tiết giao
  thông > dữ liệu traffic provider > báo chí/ban tổ chức > social/public community post.
  Social là early signal/discovery; không tự coi một bài post là sự thật đã xác minh.
- **Use case:** "Mai đi làm tuyến thường dùng có gì đáng chú ý?" → Kafka trả congestion +
  roadwork/closure + event lân cận + tác động dự kiến + route thay thế/thời điểm xuất phát.
- **Automation:** scheduler có thể chạy trước giờ đi thường lệ hoặc trước calendar event;
  chỉ báo khi có thay đổi có ý nghĩa, tránh spam.
- **Khớp kiến trúc:** module trong Function Factory (#18), tận dụng scheduler Phase 4,
  memory để lưu route quen thuộc và Error Tracing (#20) cho nguồn/API fail.
- **Lộ trình:** P0 traffic/ETA + route profile -> P1 official road closure/roadwork ->
  P2 event/social discovery + geocoding -> P3 data fusion/confidence + proactive alerts.
- **Ngày thêm:** 2026-10-01
- **Trạng thái:** chưa bắt đầu

## 27. Personalized Event Recommendation — khám phá sự kiện theo sở thích cá nhân

- **Mục tiêu:** một module discovery riêng dùng sở thích và lịch sử phản hồi của người
  dùng để tìm các sự kiện đáng quan tâm như cosplay/anime, hội chợ PC/phần cứng, gaming,
  công nghệ/AI, concert, triển lãm hoặc các nhóm sở thích khác — không gộp logic này vào
  traffic module.
- **Nguồn:** event platform, website venue/organizer, fanpage/public Facebook event,
  cộng đồng/public social posts, website hội chợ/convention và nguồn web công khai khác.
  Ưu tiên API/feed/search hợp lệ; scraping/login automation chỉ dùng khi phù hợp ToS và
  không biến tài khoản cá nhân thành dependency bắt buộc.
- **Interest profile:** lấy từ memory theo các tín hiệu minh bạch: chủ đề user tự khai,
  sự kiện đã lưu/đi, `interested/not interested`, khoảng cách chấp nhận, ngân sách, thời
  gian rảnh. Không suy diễn các thuộc tính nhạy cảm không cần thiết.
- **Recommendation:** xếp hạng theo mức khớp sở thích + thời gian + khoảng cách + độ mới
  + chất lượng/độ tin cậy nguồn. Luôn giải thích được lý do: "đề xuất vì bạn quan tâm PC
  hardware và event này ở Hà Nội cuối tuần" thay vì score hộp đen.
- **Liên kết #26:** event được #27 phát hiện có thể cấp dữ liệu sang #26 nếu nó nằm gần
  route và có khả năng ảnh hưởng giao thông; ngược lại #26 cung cấp travel time/closure
  để #27 nói luôn "đi sự kiện này mất ~35 phút, tuyến X đang cấm".
- **Calendar integration:** khi user chọn `save/interested`, Kafka có thể đưa vào calendar
  hoặc nhắc trước; hành động ghi lịch vẫn cần theo policy xác nhận của tool/calendar.
- **Feedback loop:** mỗi recommendation cho phép `quan tâm / bỏ qua / không thích loại
  này`; update profile bằng memory, không fine-tune model chỉ để học sở thích.
- **Lộ trình:** P0 manual interest tags + event search -> P1 recommendation/ranking ->
  P2 feedback learning + calendar -> P3 proactive weekly digest + traffic-aware planning.
- **Ngày thêm:** 2026-10-01
- **Trạng thái:** chưa bắt đầu
