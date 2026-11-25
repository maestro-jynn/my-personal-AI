# Kafka Companion — model chính và hội thoại real-time

Ngày: 2026-11-19. Trạng thái: thiết kế và khảo sát khả thi; chưa benchmark trên PC.
Quyết định của người dùng: làm Kafka friend companion trước; DRWF Core là harness
tích hợp sau. Tài liệu này ưu tiên hơn thứ tự backend-first cũ cho companion slice.

## 1. Mục tiêu và ranh giới

Kafka là companion có persona, giọng nói và trí nhớ xuyên phiên. Qwen3.5-9B Q4 là
model chính đã chọn. Code quản lý vòng hội thoại, context, memory và audio.
DRWF Core cung cấp năng lực hành động sau; không cần chạy DRWF cho mỗi lượt trò chuyện.

“Kiểu Neuro-sama” ở giai đoạn này nghĩa là persona nhất quán, hội thoại liên tục,
đáp lại sớm và có thể ngắt lời. Đây không phải cam kết sao chép Neuro-sama gốc hoặc
đạt cùng chất lượng. Repo tham chiếu là các bản tái tạo/dự án độc lập, không chứng
minh model hoặc kiến trúc nội bộ của Neuro-sama gốc.

Chưa đưa avatar, Twitch, tự chơi game, agent thao tác máy, fine-tune hoặc nhiều
model LLM thường trú vào slice đầu. Không thay đổi persona Kafka đã có chỉ vì dùng
Neuro làm tham chiếu.

## 2. Kết luận khả thi và giới hạn chứng cứ

- Qwen3.5-9B có giao diện hội thoại đa phương thức text/ảnh/video theo model card.
  Pipeline đề xuất dùng text từ STT và text sang TTS; không coi Qwen9B là model
  speech-to-speech có sẵn. [Qwen model card](https://huggingface.co/Qwen/Qwen3.5-9B)
- Qwen hỗ trợ non-thinking bằng tham số API/template; không dùng /nothink như một
  công tắc chính thức của Qwen3.5. Chat companion ưu tiên trả lời trực tiếp, ngắn,
  stream nội dung trả lời; không đưa reasoning sang TTS.
- Ollama có streaming và điều khiển thinking. Khi triển khai phải kiểm đúng model,
  quant, phiên bản backend và giá trị /api/show hỗ trợ; không suy từ model khác.
  [Thinking](https://docs.ollama.com/capabilities/thinking),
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

Cấu hình cũ: personal-ai/.env.example vẫn qwen2.5:7b; kafka-app/.env.example và
config.py vẫn qwen2.5:14b. Tài liệu này ghi lựa chọn mới; chưa tự đổi cấu hình hoặc
xác nhận model đã tải. Mọi thay đổi runtime tiếp theo phải đồng bộ những entrypoint này.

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

## 7. Thứ tự triển khai và tiêu chí nghiệm thu

### C0 — Companion bằng chữ
Đồng bộ cấu hình Qwen9B, adapter/model health check, stream phản hồi, tách reasoning,
persona và context budget. Chạy hội thoại tiếng Việt nhiều lượt; kiểm giữ vai,
cách xưng hô, hiểu lại khi sửa ý; ghi model/quant/backend/prompt version.
Không cần DRWF, avatar hoặc API cloud để nghiệm thu C0.

### C1 — Trí nhớ xuyên phiên
Lưu thông tin đã xác nhận, có nguồn và scope; đọc lại sau restart, cập nhật/xóa khi
người dùng yêu cầu. Không tự bịa “ký ức” chỉ vì model vừa nói ra. Lỗi memory không
được làm mất khả năng trò chuyện. Chỉ lấy context liên quan, không nhồi toàn bộ lịch sử.

### C2 — Voice theo lượt tự nhiên
Mic/VAD/STT → LLM stream → TTS theo câu. Thử im lặng, tiếng Việt có dấu/tên riêng,
câu ngắn/dài, tiếng nền; giữ text mode nếu mic/STT/TTS không sẵn sàng.

### C3 — Ngắt lời và hủy
Thử ngắt ở các thời điểm LLM đang sinh, TTS đang tạo và audio đang phát; xác nhận
không có audio cũ sống lại, không có hai phản hồi tranh nhau, và history phản ánh
đúng phần hội thoại. Kiểm echo/false barge-in riêng.

### C4 — Đánh giá companion rồi nối năng lực
Đánh giá persona, memory, độ trễ và cảm giác hội thoại với người dùng. Chỉ sau đó
thêm chủ động bắt chuyện theo opt-in/cooldown, vision nếu có nhu cầu thực tế và
DRWF bridge. Không cho mọi lượt chat đi qua debate/verification.

Đo: end-of-speech → first text, end-of-speech → first audible reply, thời gian hủy,
STT/TTS real-time factor, p50/p95, cold/warm latency, peak RAM/VRAM, persona/memory
failures. Phân biệt mục tiêu UX với số đã đo; chưa có cam kết milliseconds/FPS.
Test companion riêng trước, rồi đo lại khi game đang chạy.

## 8. Ghi chú nghiên cứu bổ sung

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

## 9. Liên kết thiết kế đã có

- [Backlog16: Neuro-style real-time](IDEA_BACKLOG.md)
- [Backlog19: persona, memory trước LoRA](IDEA_BACKLOG.md)
- [Project Master](PROJECT_MASTER.md)
- [Hardware hiện tại](HARDWARE_PLAN.md)
- [DRWF/Verification, tích hợp sau](SPEC_verification-layer.md)

Nghiên cứu này không cài model, không chạy mic/GPU và không đánh dấu milestone đã
hoàn thành. Bước thực thi đầu tiên là C0 trên code kafka-app hiện có.

## 10. Nghiên cứu fine-tune persona bổ sung (2026-11-19)

Có các pipeline thực sự train tính cách/nhập vai và chat riêng. Không kết luận dữ
liệu cá nhân quá ít trước khi kiểm kê; cũng không suy việc chạy9BQ4vừa16GB thành
train9Bvừa16GB. Xem [Companion Training Research](COMPANION_TRAINING_RESEARCH.md)
cho nguồn, giới hạn tài nguyên và cách chuẩn bị target phản hồi của Kafka.
Đây là nhánh nghiên cứu, không đổi model serving đã chọn hoặc tự bắt đầu training.

## 11. Bản nháp companion học dần và phân tích hành vi (2026-11-25)

Ý tưởng bổ sung: nghiên cứu cách hướng dẫn Kafka theo giai đoạn và lớp phân tích
đặc trưng/quy tắc hành vi từ các tương tác có bằng chứng. Tách nhận diện chủ, memory,
persona training và kỹ năng; nhận mặt không được coi là bước làm tăng trí tuệ nền.

Xem [Companion Ideas Draft](COMPANION_IDEAS_DRAFT.md) và backlog #30 cho giả thuyết
curriculum, các hướng ToMnet/AutoToM/InCharacter/Self-Refine, đề xuất PoC đọc log và
tiêu chí kiểm tra ở tình huống mới. Đây là bản nháp nghiên cứu, không thay mốc C0–C4
hoặc quyết định model serving; chưa bật tính năng hay bắt đầu training.
