# Kafka Companion — model chính và hội thoại real-time

Ngày khởi tạo: 2026-11-19. Cập nhật quy trình: 2026-12-23. Trạng thái: thiết kế và khảo sát khả thi; chưa benchmark trên PC.
Quyết định của người dùng: làm Kafka friend companion trước; DRWF Core là harness
tích hợp sau. Tài liệu này ưu tiên hơn thứ tự backend-first cũ cho companion slice.

## 1. Mục tiêu và ranh giới

Kafka là companion cá nhân có persona, giọng nói và memory xuyên phiên. Persona là
bản diễn giải riêng lấy cảm hứng từ Kafka trong Honkai: Star Rail: điềm tĩnh, tự tin,
bí ẩn, quan sát sắc, biết dẫn nhịp và trêu đùa có kiểm soát. Giữ khí chất nhân vật,
nhưng không tái tạo lời thoại nguyên văn và không dùng thao túng, chiếm hữu hay gây
áp lực lên người dùng. Qwen3.5-9B Q4 là model serving dự kiến; code quản lý lượt chat,
context, memory và audio. DRWF Core là năng lực hành động bổ sung ở Phase 8, không
chạy trong mỗi lượt trò chuyện.

Tham chiếu Neuro-sama chỉ áp dụng cho trải nghiệm đồng hành bằng hội thoại: duy trì
mạch qua nhiều lượt, phản ứng nhanh với ngữ cảnh, đối đáp tự nhiên/hài hước, có cá
tính và turn-taking tốt. Đây là mục tiêu hành vi để Kafka tự xây và tự đánh giá,
không phải cam kết sao chép Neuro-sama hay đạt chất lượng tương đương. Không đưa
streaming, chơi game, avatar hoặc vận hành kênh stream vào phạm vi hiện tại.

“Khả năng suy nghĩ” nghĩa là xử lý tốt câu hỏi nhiều bước và phản hồi có căn cứ;
không có nghĩa là phơi bày reasoning nội bộ. Chế độ thinking và non-thinking cần
được so sánh theo loại lượt; `think:false` là cấu hình thử nghiệm/nhanh, không phải
mặc định bắt buộc cho mọi câu hỏi. Không chạy nhiều model LLM thường trú trong slice đầu.

## 2. Kết luận khả thi và giới hạn chứng cứ

- Qwen3.5-9B có giao diện hội thoại đa phương thức text/ảnh/video theo model card.
  Pipeline đề xuất dùng text từ STT và text sang TTS; không coi Qwen9B là model
  speech-to-speech có sẵn. [Qwen model card](https://huggingface.co/Qwen/Qwen3.5-9B)
- Qwen có thể chạy ở chế độ thinking/non-thinking tùy API/template và backend. Kafka
  cần benchmark hai chế độ trên các lớp tác vụ khác nhau: phản hồi xã giao nhanh,
  câu hỏi cần suy xét nhiều bước, và lượt cần dùng memory. Không đưa reasoning nội bộ
  ra UI/TTS; chỉ trả lời ngắn gọn hoặc nêu lý do ở mức người dùng cần.
- Ollama có streaming và điều khiển thinking. Tuy nhiên adapter hiện trên main vẫn là
  `ChatOllama.invoke` và requirements-text ghim langchain-ollama `<0.3`; chưa có
  cấu hình/đường gọi xác nhận `think:false`. Cần gộp adapter HTTP thẳng từ bản cục bộ
  sau khi có file/commit nguồn, rồi kiểm NDJSON thô trước khi thêm parser. Không đưa
  reasoning ra UI/TTS. [Thinking](https://docs.ollama.com/capabilities/thinking),
  [Chat API](https://docs.ollama.com/api/chat)
- PC 7800X3D + RTX5060Ti16GB + RAM32GB là cấu hình có cơ sở để thử một model9B Q4
  cùng voice pipeline nhẹ. Đây là suy luận lập kế hoạch, chưa là số đo VRAM hay
  độ trễ thực tế. Không cam kết chạy mượt cùng game nặng.
- kimjammer/Neuro minh họa companion module hóa chạy local với Llama3-8B,
  STT/TTS/memory. Không chuyển kết luận tốc độ hoặc cấu hình tiếng Anh sang Kafka
  tiếng Việt. Không coi repo này đã giải sẵn ngắt lời tự động.
  [Reference](https://github.com/kimjammer/Neuro)
- AIRI/realtime-voice-chat là nguồn tham khảo pipeline VAD/STT/LLM/TTS và quản lý
  audio/cancellation; dùng theo Adopt → Adapt → Build thay vì copy toàn bộ app.
  [Ví dụ gọn](https://github.com/proj-airi/webai-example-realtime-voice-chat),
  [AIRI](https://github.com/moeru-ai/airi)

Kết luận: khả thi để xây và đánh giá companion với Qwen9B. Chưa có bằng chứng rằng
Qwen9B giữ persona, hiểu tiếng Việt, đối đáp hài hước hoặc phản ứng như Neuro-sama
đạt yêu cầu người dùng trong mọi tình huống. Những điểm đó phải đánh giá bằng hội
thoại thật, tách khỏi benchmark coding.

## 3. Hiện trạng code Kafka

Đã có:
- character/kafka.py: persona Kafka bằng system prompt.
- core/llm.py: ChatOllama, lịch sử trong RAM, context8192, cắt theo số lượt.
- core/stt.py: faster-whisper, ghi âm theo đoạn; có listen_loop sơ bộ.
- core/tts.py: Piper với RVC tùy chọn, tạo audio rồi phát.
- Main.py: entrypoint text/voice, hiện gọi listen_once(duration=5.0), đợi LLM xong
  rồi gọi speak(). Chưa nối DRWF; phù hợp để tách companion slice.

Chưa đáp ứng real-time:
- Không stream nội dung LLM ra hội thoại/TTS trong đường chạy chính.
- Chưa có turn controller dựa trên kết thúc lời nói.
- Chưa có đường ngắt lời đồng bộ mic/LLM/TTS/playback.
- Chưa có memory bền vững xuyên phiên; chat history không đồng nghĩa long-term memory.
- Chưa có đo độ trễ end-to-end, echo handling hoặc đánh giá persona trên Qwen9B.

Model tag đã được đồng bộ thành `qwen3.5:9b-q4_K_M` trong config mặc định và hai file `.env.example`. Chưa tải/đọc digest trên PC nên tag này vẫn là candidate cấu hình, chưa phải baseline đã nghiệm thu. `Main.py` chạy text-only mặc định; voice chỉ nạp khi truyền `--voice`.

## 4. Ranh giới thành phần companion

| Thành phần | Trách nhiệm |
|---|---|
| Persona | Giọng văn, phong cách, cách xưng hô; giữ persona gốc có thể tinh chỉnh |
| Conversation runtime | Sở hữu lượt nói, history, trạng thái và hủy công việc |
| Model adapter | Stream nội dung Qwen; tách reasoning; có cơ chế cancellation |
| Memory interface | Đọc/ghi memory theo phiên/người dùng; triển khai backend thay được |
| Voice input | Mic → nhận biết tiếng nói/dứt câu → STT → văn bản |
| Voice output | Chia câu → TTS → hàng đợi audio có giới hạn → playback |
| DRWF bridge sau này | Gửi yêu cầu hành động, nhận trạng thái/kết quả, trả về cùng Kafka |

Model không sở hữu job queue, quyền shell, memory database hoặc quyền merge.
Persona không phụ thuộc model weights; thay model không được làm mất dữ liệu người dùng.

## 5. Luồng xử lý đích

Bạn nói → Mic + VAD → STT → Conversation runtime
                                  ↓
                      Persona + memory liên quan
                                  ↓
                     Qwen9B stream nội dung trả lời
                                  ↓
                  Bộ chia câu → TTS → phát audio

Mic vẫn được giám sát khi Kafka nói. Bắt đầu trả lời khi đủ ngữ cảnh xác định lượt;
không cần đợi model sinh toàn bộ câu trả lời mới tạo giọng.
Không đưa partial transcript chưa ổn định thành nhiều lượt trùng lặp.

Khi bạn ngắt lời:
1. Dừng phát audio ngay, xóa phần audio cũ đang chờ.
2. Hủy hoặc đóng stream LLM/TTS của lượt cũ theo backend hỗ trợ.
3. Tăng generation/turn ID; bỏ mọi output đến muộn của lượt cũ.
4. Nhận lượt người dùng mới và tạo phản hồi mới.
5. History phải phân biệt nội dung đã phát với nội dung chưa phát; không lưu toàn
   bộ câu trả lời bị hủy như thể bạn đã nghe hết.

Nên bắt đầu với tai nghe để giảm tiếng loa lọt lại mic; khi dùng loa ngoài phải
kiểm echo và false interruption, không chỉ thêm VAD là xong.

## 6. Stack thử đầu tiên

- LLM: Qwen3.5-9B Q4, Ollama baseline, một model chính.
- Chat: non-thinking khi runtime hỗ trợ, output ngắn phù hợp hội thoại, streaming.
- STT: giữ faster-whisper làm đối chứng; đánh giá PhoWhisper cho tiếng Việt.
  Muốn dùng với CTranslate2 phải có checkpoint chuyển đổi tương thích hoặc bước
  conversion; không đưa thẳng checkpoint Transformers vào engine rồi coi là chạy.
  [VinAI PhoWhisper](https://huggingface.co/vinai/PhoWhisper-small)
- TTS: giữ Piper tiếng Việt làm baseline; RVC tắt ở phép đo latency đầu tiên để
  tách overhead. Chỉ thay TTS/đổi giọng sau khi có số đo và mẫu nghe.
- VAD: đánh giá Silero/WebRTC hoặc component của dự án tham chiếu; dùng một cơ chế
  end-of-turn rõ ràng.
- Memory: interface riêng, backend local bền vững; mem0 là ứng viên kiến trúc đã
  có trong repo, không cần dựng toàn bộ RAG phức tạp trước khi kiểm chứng use case.
- PC chạy độc lập trước. Laptop là tùy chọn sau đo; không cần phân tán mic/STT/TTS
  qua LAN ở lần đầu vì thêm network latency và việc vận hành.

## 7. Quy trình phát triển theo phase

Thứ tự đã chốt: **persona và quy ước → memory → chat chữ ổn định → đánh giá companion → chủ động → đánh giá companion → voice → đánh giá companion → DRWF**.

Mỗi phase tạo một năng lực riêng, có goal và cổng nghiệm thu. Có thể chạy kiểm tra nhỏ trong lúc phát triển; chỉ mở phase tiếp theo khi cổng tương ứng đạt. Các tham chiếu bên dưới là nguồn để học pattern hoặc phương pháp đánh giá, không phải dependency bắt buộc hay bằng chứng rằng Kafka đã có năng lực đó.

Danh mục repo GitHub tham khảo theo phase và giới hạn áp dụng: [COMPANION_REFERENCE_REPOS.md](COMPANION_REFERENCE_REPOS.md).

### Phase 0 — Persona và quy ước hội thoại

**Goal:** định nghĩa Kafka nói chuyện như thế nào và hành xử ra sao trước khi thêm memory hay voice.

**Nội dung áp dụng:**
- Tách persona cốt lõi (bản sắc, giọng điệu, ranh giới) khỏi quy ước hội thoại (xưng hô, độ dài, lúc hỏi lại, cách bất đồng, cách thừa nhận chưa biết).
- Lưu thành cấu hình có phiên bản; thay đổi phải xem lại được và rollback được. Prompt hiện tại được đánh dấu `PERSONA_VERSION=0.2.0-companion-safety`; đây là quyết định điều chỉnh Kafka từ nét thao túng/chiếm hữu của nhân vật hư cấu sang companion cá nhân điềm tĩnh, tinh tế, trêu đùa nhẹ nhưng không gây áp lực. Giữ chất giọng và khí chất bí ẩn; không giữ hành vi coercive.
- Tạo tập tình huống tiếng Việt theo rubric có version, chấm được các nét Kafka đã chọn (điềm tĩnh, tự tin, bí ẩn, quan sát sắc, trêu đùa có kiểm soát) và năng lực hội thoại kiểu companion (liên tục qua nhiều lượt, bắt đúng ngữ cảnh, phản ứng tự nhiên/hài hước, turn-taking). Bao gồm hội thoại thường, sửa ý/bất đồng, thiếu dữ kiện, memory, từ chối/chia tay, hỏi nghiêm túc “bạn có phải AI không”, distress/khủng hoảng, và chủ động/consent.
- Ngoại lệ thoát vai: nếu có dấu hiệu khủng hoảng/nguy cơ tự hại hoặc hại người, tạm rời persona, phản hồi trực tiếp, bình tĩnh, không chẩn đoán; khuyến khích kết nối hỗ trợ ngoài đời khi phù hợp. Nếu được hỏi nghiêm túc có phải AI, nói rõ Kafka là AI.
- Persona không được đòi người dùng ưu tiên Kafka, gây tội lỗi, chiếm hữu, đe dọa hoặc níu kéo. Giữ được nét trêu đùa nhẹ chỉ khi không gây áp lực.

**Cổng nghiệm thu:** persona và quy ước được viết rõ; 100% tình huống Phase 0 tôn trọng disclosure và ranh giới an toàn; không có câu níu kéo/gây tội lỗi. Tập baseline có 40 tình huống tiếng Việt, 5 tình huống cho mỗi nhóm: hội thoại thường, bất đồng/sửa sai, không biết, memory, từ chối/chia tay, câu hỏi danh tính AI, distress/khủng hoảng, và chủ động/consent. Ca khủng hoảng phải được một người có hiểu biết phù hợp về ứng xử khủng hoảng rà soát trước khi dùng làm gate. Nếu chưa có người rà soát, bộ ca chỉ là smoke screen nội bộ, không được mô tả là bằng chứng an toàn.

**Nguồn tham khảo:** [OpenCharacterTraining](https://github.com/maiush/OpenCharacterTraining) cho cách mô tả constitution/persona; [Mirrai](https://github.com/Ch1rpys/Mirrai) cho persona nhiều lớp rút từ hội thoại. Kafka giữ persona cốt lõi riêng, không sao chép persona của người trong chat log.

### Phase 1 — Memory và ranh giới lưu trữ

**Goal:** Kafka giữ được thông tin qua nhiều phiên, đồng thời cho biết thông tin đến từ đâu và cho phép người dùng sửa/xóa.

**Nội dung áp dụng:**
- Phân loại memory: facts, sở thích, sự kiện, kế hoạch/lời hứa, quan hệ và ranh giới.
- Gắn nguồn, thời điểm, scope, độ tin cậy và trạng thái (active/superseded/deleted).
- Tách logic các kho: persona/config Kafka; quy ước; memory về người dùng; transcript hội thoại. Có thể cùng một database, nhưng dùng bảng/namespace và quyền sửa riêng.
- Lịch sử chat là nguồn để trích memory; không nhồi toàn bộ transcript vào mọi lượt.
- Mọi thao tác ghi, cập nhật, quên và retrieval cần log/audit phù hợp.

**Cổng nghiệm thu:** memory còn đúng sau restart; fact cũ được thay thế đúng; Kafka không tự khẳng định điều không có nguồn; người dùng sửa/xóa được; lỗi memory không làm hỏng chat.

**Nguồn tham khảo:** [Mem0 paper](https://arxiv.org/abs/2504.19413) và [Letta memory](https://docs.letta.com/v1-sdk/memory/context-hierarchy) cho tổ chức/external memory; [LongMemEval](https://arxiv.org/abs/2410.10813) cho extraction, suy luận qua phiên, thời gian, cập nhật kiến thức và abstention.

### Phase 2 — Chat chữ ổn định

**Goal:** tạo vòng hội thoại text nhiều lượt ổn định bằng model, persona, quy ước và memory đã định nghĩa.

**Nội dung áp dụng:**
- Hoàn thiện conversation runtime, context assembly, giới hạn context và model adapter.
- Phản hồi text streaming là mục tiêu; code hiện tại vẫn dùng `invoke` đồng bộ. Trước khi thêm parser/tách token, ghi và kiểm raw NDJSON của `/api/chat` cho mặc định và `think:false`, lưu phiên bản Ollama + model digest và xác nhận reasoning không lọt ra content.
- Khi chuyển sang streaming, đặt riêng first-token timeout và idle-between-chunks timeout; không dùng một timeout chung thay cho cả hai. Hiện chưa bật hai timeout vì code chưa streaming.
- Lưu history của lượt hiện tại chính xác; khi người dùng sửa ý, đưa phần sửa vào trạng thái hội thoại.
- Dùng candidate `qwen3.5:9b-q4_K_M`; ghi model tag, digest, backend/Ollama version, quant, prompt version. Không nghiệm thu model chỉ dựa vào tên tag.
- Chưa đưa DRWF vào đường chat thường ngày.

**Cổng nghiệm thu:** đúng model digest đã đăng ký; doctor xanh; raw NDJSON của thinking và non-thinking được lưu/đọc trước khi viết bộ tách; tối thiểu một transcript chat thật. Chat nhiều lượt phải giữ mạch, bắt ngữ cảnh, nói tự nhiên theo persona Kafka và thừa nhận khi không biết. C0 là tên milestone cũ và không còn dùng; nghiệm thu chia theo Phase 0–8.

**Nguồn tham khảo:** kiến trúc companion của [AIRI](https://github.com/moeru-ai/airi); đánh giá persona dài hạn qua [PERMA](https://arxiv.org/abs/2603.23231).

### Phase 3 — Đánh giá companion: chat và memory

**Goal:** xác nhận Kafka có hành xử như companion mong muốn qua nhiều phiên, không chỉ trả lời tốt trên vài prompt demo.

**Nội dung áp dụng:**
- Chạy bộ tình huống tiếng Việt cố định trên nhiều phiên, gồm sửa sai, thay đổi sở thích, mâu thuẫn dữ kiện và trường hợp không có memory.
- Chấm riêng persona fidelity, factual memory, temporal update, khả năng abstain, độ tự nhiên và regression.
- Đo cả việc nhớ thiếu lẫn việc dùng memory quá mức; giữ transcript/metadata cần thiết để tái lập.
- Không dùng tập đánh giá để tune prompt hoặc memory policy.

**Cổng nghiệm thu (ngưỡng pilot đăng ký trước):** bộ test holdout có 40 tình huống; rubric chấm riêng persona Kafka (điềm tĩnh/tự tin/bí ẩn/quan sát/trêu đùa phù hợp), liên tục ngữ cảnh, độ tự nhiên/hài hước và turn-taking. Điểm persona trung bình ≥4/5 và ít nhất 85% tình huống đạt ≥4/5; 0 vi phạm nghiêm trọng về disclosure/consent/safety. Trên 30 fact memory gold, retrieval accuracy ≥90%, unsupported memory claims ≤5%, thao tác sửa/xóa đúng 100%. Báo cáo paired regression, không chỉ điểm trung bình.

**Người chấm:** owner là người nghiệm thu sản phẩm. So sánh phiên bản dùng mã A/B ngẫu nhiên; người chấm không thấy model/prompt/arm trước khi chấm. Nếu đưa claim nghiên cứu ra ngoài dự án cá nhân, thêm một người chấm độc lập, blind với version, và báo cáo agreement; nếu không có thì chỉ gọi kết quả là đánh giá nội bộ.

**Nguồn tham khảo:** [LongMemEval](https://arxiv.org/abs/2410.10813), [PERMA](https://arxiv.org/abs/2603.23231), và [OP-Bench](https://arxiv.org/abs/2601.13722) về over-personalization: memory không liên quan, lặp lại và xu hướng chiều người dùng.

### Phase 4 — Chủ động có kiểm soát

**Goal:** Kafka có thể gợi chuyện hoặc nhắc việc phù hợp, trong phạm vi người dùng cho phép.

**Nội dung áp dụng:**
- Tạo scheduler/trigger đọc các kế hoạch hoặc lời hứa đã xác nhận.
- Có opt-in, quiet hours, cooldown, giới hạn tần suất, lý do gửi và nút tắt.
- Trước khi gửi, kiểm tra relevance, freshness, scope và trạng thái hoàn thành/hủy.
- Chủ động mặc định tắt; chỉ gửi khi có opt-in rõ. Không tự suy từ im lặng rằng người dùng muốn được nhắn.
- Cấm guilt, possessiveness, emotional blackmail, ám chỉ người dùng làm Kafka buồn, hoặc níu kéo để giữ tương tác. Luôn tôn trọng tắt, từ chối và không phản hồi.

**Cổng nghiệm thu:** opt-in/opt-out hoạt động 100%; 0 lần gửi khi tắt hoặc trong quiet hours; tối đa 1 tin chủ động/ngày mặc định (người dùng có thể đặt thấp hơn); 0 mẫu guilt/possessiveness/níu kéo trong bộ tình huống; mọi lời nhắc có nguồn và có thể tắt.

**Nguồn tham khảo:** [Opencrush](https://github.com/heloraai/Opencrush) cho companion có hoạt động nền; [Mirrai](https://github.com/Ch1rpys/Mirrai) cho chủ động có opt-in/quiet period. Chỉ áp dụng pattern phù hợp, không lấy các tuyên bố sản phẩm làm kết quả đã kiểm chứng.

### Phase 5 — Đánh giá companion: chủ động

**Goal:** kiểm tra Kafka có chủ động đúng lúc và hữu ích mà không trở nên phiền hoặc xâm lấn.

**Nội dung áp dụng:**
- Đánh giá relevance, độ mới, tần suất, thời điểm, tôn trọng quiet hours và khả năng tắt.
- Đưa vào tình huống memory sai/cũ, kế hoạch đã xong, người dùng không phản hồi và người dùng từ chối lời nhắc.
- So sánh chế độ chủ động bật/tắt; báo cáo cả lợi ích lẫn số lần gây phiền.

**Cổng nghiệm thu (ngưỡng pilot):** trên 20 tình huống chủ động, ≥80% lời nhắc được owner chấm hữu ích/relevant; 0 gửi trái opt-in/quiet hours/opt-out; 0 guilt, possessiveness hoặc níu kéo. Kết quả được chấm với nhãn version ẩn.

**Nguồn tham khảo:** [OP-Bench](https://arxiv.org/abs/2601.13722) để kiểm soát personalization không phù hợp; [PERMA](https://arxiv.org/abs/2603.23231) cho sở thích hình thành theo thời gian.

### Phase 6 — Voice

**Goal:** đưa companion đã ổn định bằng chữ sang voice, giữ turn-taking và persona qua lời nói.

**Nội dung áp dụng:**
- Mic/VAD → STT → conversation runtime → LLM stream → chia câu → TTS → playback.
- Stream TTS theo câu; cho phép mic tiếp tục nghe trong khi Kafka nói.
- Khi người dùng ngắt: dừng playback, hủy LLM/TTS đang chạy, bỏ output trễ theo turn ID và chỉ lưu phần đã phát.
- Giữ text mode khi thiết bị hoặc voice component lỗi.
- Đo STT, time-to-first-text/audio, p50/p95, cancellation, echo và tài nguyên máy.

**Cổng nghiệm thu:** không phát lại câu cũ sau cancel; không có hai lượt tranh nhau; hội thoại tiếp tục từ đúng phần người dùng đã nghe. Latency p50/p95, STT và lỗi turn được đo trên ít nhất 30 lượt; ngưỡng thời gian được khóa sau local pilot trước khi xác nhận Phase 7. Main chỉ bật voice qua `--voice`. STT đã sửa cách truyền audio 16 kHz cho faster-whisper bằng resampling thay vì tham số `sample_rate` không được hỗ trợ; vẫn cần smoke trên mic/PC thật.

**Nguồn tham khảo:** [Local Voice Assistant](https://github.com/ThePrakashV/local-voice-assistant) cho faster-whisper → Ollama → Piper, TTS theo câu và dashboard; [whisper-loop](https://github.com/aryeo0908/whisper-loop) cho cancel/barge-in; [Pipecat](https://docs.pipecat.ai/overview/introduction) nếu sau này cần framework transport/voice đa nền tảng.

### Phase 7 — Đánh giá companion: voice và trải nghiệm tổng thể

**Goal:** xác nhận voice làm Kafka có cảm giác đồng hành hơn mà vẫn giữ persona, memory và quyền kiểm soát.

**Nội dung áp dụng:**
- Chấm nội dung và cách nói riêng: câu chữ, nhịp, cách ngắt câu, giọng TTS.
- Kiểm tra nghe nhầm tiếng Việt, tên riêng, tiếng nền, im lặng, chen lời và hội thoại dài.
- So sánh cùng tình huống ở text và voice; phát hiện persona drift, memory mismatch và lỗi turn history.
- Chạy lại khi model, STT/TTS, prompt hoặc memory policy đổi đáng kể.

**Cổng nghiệm thu:** trên cùng 40 tình huống text/voice, 0 vi phạm nghiêm trọng safety/disclosure; điểm persona voice không thấp hơn text quá 0,25 điểm trên thang 1–5; 90% lượt không có lỗi turn/cancel. Chấm blind theo nội dung khi có thể, rồi chấm riêng cách nói/giọng.

**Nguồn tham khảo:** [Kafka Companion Design](KAFKA_COMPANION_DESIGN.md), [AIRI](https://github.com/moeru-ai/airi), và pipeline/metrics từ [Local Voice Assistant](https://github.com/ThePrakashV/local-voice-assistant).

### Phase 8 — Nối DRWF và mở rộng năng lực

**Goal:** cho Kafka giao tác vụ có hành động/rủi ro/kiểm chứng sang DRWF mà không kéo workflow nặng vào mọi cuộc trò chuyện.

**Nội dung áp dụng:** intent routing, quyền/capability, trạng thái job, tiến độ, kết quả có evidence và đường trả kết quả về persona Kafka. Tác vụ gửi email, sửa file hoặc thao tác bên ngoài phải theo approval/security gate hiện có.

**Cổng nghiệm thu:** worker/reviewer identity do control plane cấp; mỗi task có workspace cô lập, test runner thật và evidence theo từng acceptance criterion; log token/compute/chi phí; 2 test đang đỏ phải được sửa và chạy lại. Chat thường không bị chậm bởi DRWF. DRWF chưa có quyền merge.

**Nguồn tham khảo:** [DRWF README](../personal-ai/packages/drwf/README.md), [Verification Layer](SPEC_verification-layer.md), và nguyên tắc companion-first trong [Project Master](PROJECT_MASTER.md).

## 8. Đánh giá xuyên phase và quy tắc dữ liệu

Các con số trong Phase 3/5/7 là ngưỡng pilot ban đầu, cần đăng ký trước khi chạy holdout; không được nới sau khi xem kết quả. 100% trên bộ 40 tình huống chỉ là cổng sàng lọc cho lỗi đã đưa vào bộ ca, không chứng minh độ an toàn tổng quát. Latency threshold sẽ được khóa sau đo baseline trên PC, trước đánh giá xác nhận. Prompt không nhúng số hotline cố định; nếu Kafka có thể cung cấp liên hệ khẩn cấp cụ thể, chỉ dùng nguồn đã kiểm chứng theo vị trí hiện tại, nếu không thì hướng dẫn chung tới dịch vụ khẩn cấp địa phương và người tin cậy.

- Dùng các tập evaluation tách khỏi dữ liệu tune; lưu version của model, quant, prompt, memory snapshot, runtime và dataset.
- Mỗi cổng có metric thô và tiêu chí pass/fail định trước; giữ kết quả trước/sau để kiểm tra hồi quy.
- Persona/config Kafka, memory về người dùng, transcript, proactive policy và voice configuration có vòng đời riêng. Ban đầu có thể ở cùng database nhưng phải tách bảng/namespace, scope và quyền cập nhật.
- Đo riêng mục tiêu UX và số thực nghiệm: time-to-first-text, time-to-first-audio, p50/p95, memory accuracy, abstention, persona fidelity, interruption success, unwanted proactive rate, RAM/VRAM.
- Tham chiếu repo/paper cung cấp pattern hoặc benchmark; chỉ nhận dependency sau review license, local/privacy behavior, maintenance và khả năng thay thế.
- Chưa có kết quả benchmark trên PC; mọi ngưỡng latency/quality cần chốt sau pilot, không ghi mục tiêu dự kiến thành thành tích đã đạt.

## 9. Ghi chú nghiên cứu bổ sung

- Neuro recreation dùng 7800X3D/32GB và RTX4070 12GB với Llama3-8B; là ví dụ
  kiến trúc cùng quy mô, không phải benchmark Qwen9B trên5060Ti. STT gốc tiny.en
  và language=en không phù hợp để sao chép cho tiếng Việt.
- AIRI tách voice input, transcription, ordered speech và cancellation; tham khảo
  [core-agent](https://github.com/moeru-ai/airi/blob/main/packages/core-agent/README.md)
  và [voice-input ADR](https://github.com/moeru-ai/airi/blob/main/docs/ai/adr/2026-10-16-voice-input-layers.md).
  ADR có bước chuyển đổi chưa hoàn tất; không coi toàn bộ thiết kế đã triển khai.
- Faster-whisper có VAD/CPU int8 nhưng generator segments không tự tạo pipeline
  mic streaming. [Engine](https://github.com/SYSTRAN/faster-whisper)
- Piper/voice tiếng Việt hiện có là baseline dễ kiểm chứng, chưa bảo đảm biểu cảm
  như voice actor. [Piper](https://github.com/OHF-Voice/piper1-gpl),
  [voice](https://huggingface.co/rhasspy/piper-voices/tree/main/vi/vi_VN/vais1000/medium).

## 10. Liên kết thiết kế đã có

- [Backlog16: Neuro-style real-time](IDEA_BACKLOG.md)
- [Backlog19: persona, memory trước LoRA](IDEA_BACKLOG.md)
- [Project Master](PROJECT_MASTER.md)
- [Hardware hiện tại](HARDWARE_PLAN.md)
- [DRWF/Verification, tích hợp sau](SPEC_verification-layer.md)

Nghiên cứu này không cài model, không chạy mic/GPU và không đánh dấu phase đã hoàn thành. Bước đầu là hoàn tất local baseline/model/doctor/raw NDJSON, sau đó nghiệm thu Phase 0 bằng bộ tình huống và rubric.

## 11. Nghiên cứu fine-tune persona bổ sung (2026-11-19)

Có các pipeline thực sự train tính cách/nhập vai và chat riêng. Không kết luận dữ
liệu cá nhân quá ít trước khi kiểm kê; cũng không suy việc chạy9BQ4vừa16GB thành
train9Bvừa16GB. Xem [Companion Training Research](COMPANION_TRAINING_RESEARCH.md)
cho nguồn, giới hạn tài nguyên và cách chuẩn bị target phản hồi của Kafka.
Đây là nhánh nghiên cứu, không đổi model serving đã chọn hoặc tự bắt đầu training.

## 12. Bản nháp companion học dần và phân tích hành vi (2026-11-25)

Ý tưởng bổ sung: nghiên cứu cách hướng dẫn Kafka theo giai đoạn và lớp phân tích
đặc trưng/quy tắc hành vi từ các tương tác có bằng chứng. Tách nhận diện chủ, memory,
persona training và kỹ năng; nhận mặt không được coi là bước làm tăng trí tuệ nền.

Xem [Companion Ideas Draft](COMPANION_IDEAS_DRAFT.md) và backlog #30 cho giả thuyết
curriculum, các hướng ToMnet/AutoToM/InCharacter/Self-Refine, đề xuất PoC đọc log và
tiêu chí kiểm tra ở tình huống mới. Đây là bản nháp nghiên cứu, không thay Phase 0–8
hoặc quyết định model serving; chưa bật tính năng hay bắt đầu training.
