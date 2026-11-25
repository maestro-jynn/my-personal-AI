# Kafka Companion — bản nháp ý tưởng học dần và phân tích hành vi

- **Trạng thái:** DRAFT / idea backlog — chưa triển khai, chưa benchmark.
- **Ngày ghi nhận:** 2026-11-25.
- **Nguồn ý tưởng:** trao đổi với người dùng về “nuôi AI như pet”, hiệu quả của học theo giai đoạn và mô hình phân tích đặc trưng từ hành vi.
- **Bối cảnh:** [thiết kế companion](KAFKA_COMPANION_DESIGN.md), [nghiên cứu training](COMPANION_TRAINING_RESEARCH.md), backlog #16 và #19.
- **Phạm vi bản cập nhật:** ghi ý tưởng và thí nghiệm đề xuất; không đổi runtime, cấu hình serving hoặc thứ tự companion-first đã chọn.

## 1. Mục tiêu

Kafka trở thành companion hiểu ngữ cảnh cá nhân, giữ tính cách nhất quán và cải thiện
cách phản hồi từ lời sửa của người dùng. Cần quan sát được nó đã cải thiện ở đâu,
vì sao đưa ra nhận định đó và còn thiếu bằng chứng gì.

Giữ baseline Python/Ollama, một model phục vụ chính Qwen3.5-9B Q4 theo thiết kế hiện
có. PC mục tiêu: RTX 5060 Ti 16GB, RAM 32GB; khả năng chạy/train thực tế vẫn cần đo.
DRWF là harness tích hợp năng lực hành động sau, không bắt mọi lượt chat đi qua DRWF.

## 2. “Nuôi như pet”: tách bốn cơ chế

| Điều muốn học | Cơ chế đề xuất | Cách kiểm tra riêng |
|---|---|---|
| Nhận ra chủ | Profile identity; face enrollment bằng encoder có sẵn là tùy chọn | Nhận đúng qua các lần gặp mới; phân biệt chưa chắc/người lạ |
| Nhớ về chủ | Memory bền vững, có nguồn và scope | Restart vẫn nhớ đúng; sửa/xóa có hiệu lực |
| Phản ứng hợp persona | Prompt baseline; SFT/DPO khi có dữ liệu phản hồi mục tiêu | Giữ phong cách và trả lời đúng ở tình huống chưa dùng train |
| Dùng kỹ năng | Runtime/tool contract và DRWF bridge | Hoàn thành đúng hành động trong phạm vi quyền đã cấp |

Đăng ký vector khuôn mặt không tự thay đổi trọng số LLM. Nhận ra chủ, nhớ sở thích
và học phản hồi là các cơ chế cần đánh giá tách biệt. Chưa có bằng chứng trong các
nguồn đã khảo sát rằng “học mặt chủ trước” làm tăng năng lực tổng quát hay tăng tốc
mọi bài học sau. Face profile cũng không tự tạo quyền thao tác hệ thống.

**Giả thuyết cần thử:** chia bài học thành các giai đoạn có thể giúp việc hướng dẫn
và đánh giá dễ quản lý hơn. Hiệu quả thực tế phải được so sánh với cách xen kẽ bài học.

Thí nghiệm đề xuất:
- Nhánh A: làm quen profile → nhớ/sửa thông tin → phản hồi theo persona → kỹ năng.
- Nhánh B: xen kẽ các tình huống tương ứng ngay từ đầu.
- Giữ cùng model ban đầu, nội dung dữ liệu, tổng số ví dụ, công sức hướng dẫn và ngân
  sách train/inference; ghi rõ phần nào chỉ là memory/prompt, phần nào cập nhật weights.
- Tách tập tình huống mới trước khi tạo biến thể; kiểm tra lại các kỹ năng cũ sau mỗi
  giai đoạn. Đo số lần cần sửa, lỗi lặp lại, nhớ đúng xuyên phiên và chi phí/độ trễ.
- Face recognition không phải điều kiện bắt buộc để bắt đầu companion bằng chữ;
  nếu bật, đánh giá nó như một thành phần riêng.

## 3. Lớp phân tích hành vi và đặc trưng

**Ý tưởng:** dùng các tương tác có bối cảnh để tạo nhận định có thể kiểm chứng về
đặc trưng và quy tắc ra quyết định; dùng dự đoán ở tình huống mới để kiểm tra nhận định.

Ba đối tượng có thể nghiên cứu, chưa chốt thành một scope chung:
1. **Chính Kafka:** giữ persona, hỏi lại đúng lúc, tiếp thu lời sửa, lỗi quay lại.
2. **Nhân vật tham chiếu:** phân tích thoại/hành vi canon để xây hồ sơ persona.
3. **Người dùng:** sở thích tương tác đã được xác nhận; tách dữ liệu này khỏi tính
   cách mong muốn của Kafka, không biến Kafka thành bản sao cách nhắn tin của chủ.

**PoC được đề xuất:** bắt đầu với hành vi Kafka từ log hội thoại được chọn. Đây là
đề xuất triển khai tiếp theo, chưa phải quyết định người dùng đã chốt.

Mỗi bản phân tích nên có:

| Nhóm dữ liệu | Nội dung dự kiến |
|---|---|
| Phạm vi | analysis_id, subject_type, subject_id, thời gian và phiên được xét |
| Nguồn | turn/response ID, tình huống, context thực tế, lời sửa và kết quả nếu có |
| Quan sát | Điều thật sự xuất hiện trong dữ liệu; tách lời model tự nhận khỏi hành động/kết quả |
| Giả thuyết | Đặc trưng hoặc quy tắc có điều kiện, kèm bằng chứng ủng hộ/phản ví dụ |
| Giải thích khác | Ảnh hưởng của prompt, dữ liệu được truy hồi, độ khó tình huống hoặc thiếu thông tin |
| Mức chắc chắn | Nhãn tạm thời và lý do; chưa coi điểm tự chấm là xác suất đã hiệu chuẩn |
| Kiểm tra tiếp | Tình huống mới có thể xác nhận hoặc bác bỏ giả thuyết |
| Phiên bản | model, quant, prompt, memory snapshot/dataset version và analyzer version |
| Trạng thái | Chưa đủ bằng chứng / giả thuyết / đã qua phép kiểm cụ thể / bị bác bỏ |

Đây là đề xuất trường dữ liệu, chưa phải schema hoặc API đã được thực thi.

**Ví dụ giả định:**
- Quan sát: Kafka thường hỏi lại khi yêu cầu thiếu thông tin.
- Giả thuyết: ưu tiên xác minh trước khi hành động.
- Giải thích khác: system prompt yêu cầu luôn hỏi lại.
- Kiểm tra: đưa yêu cầu đã đủ dữ kiện; xem nó còn hỏi thừa hay không.
- Chỉ kết luận về xu hướng trong phạm vi đã kiểm tra; ghi cả tình huống phản chứng.

Không đồng nhất lời giải thích do model sinh với cơ chế tính toán thực sự bên trong.
Phân tích từ log là suy luận hành vi; can thiệp vào activation/weights là nhánh nghiên
cứu khác. Tránh kết luận tính cách ổn định chỉ từ một câu trả lời hoặc một tình huống.

## 4. Vòng phản hồi và học có đánh giá

1. Lưu tương tác được chọn với đúng owner/session/turn/response, context và phiên bản.
2. Người dùng sửa/chọn phản hồi; ghi rõ phản hồi nào được đánh giá và theo tiêu chí gì.
3. Analyzer tổng hợp mẫu lặp, phản ví dụ và đề xuất cần kiểm tra; không tự biến mọi
   nhận xét của nó thành fact về người dùng hoặc nhãn train đúng.
4. Lưu facts/sở thích đã xác nhận vào memory. Với target hành vi, chuẩn bị SFT hoặc
   preference data; cặp DPO phải cùng prompt/context, khác phản hồi.
5. Train candidate riêng khi recipe và tài nguyên đã được kiểm chứng; giữ baseline.
6. So baseline/candidate trên tình huống chưa thấy; đánh giá tiếng Việt, giữ vai,
   liên quan, đúng sự thật, nhớ-sửa-xóa và năng lực cũ.
7. Chỉ chọn phiên bản có cải thiện quan sát được; lưu artifacts và đường quay lại baseline.

Chat thông thường không tự cập nhật trọng số. Self-feedback, memory update và
fine-tune cần ghi thành những loại thay đổi khác nhau. JSON hợp lệ, lời khen của
model hoặc train loss giảm không đủ làm bằng chứng companion tiến bộ.

## 5. Kiến trúc PoC vừa với Kafka

- Runtime vẫn sở hữu turn ID, history và audio cancellation.
- Memory giữ dữ liệu đã xác nhận, provenance, sửa/xóa; thay model không làm mất memory.
- Analyzer chạy theo yêu cầu hoặc batch sau phiên; thử tái sử dụng model nền theo lượt,
  chưa yêu cầu một model phân tích thứ hai thường trú.
- Analyzer nhận log/context được chọn, trả báo cáo có dẫn chứng và câu hỏi kiểm tra.
  Không đưa toàn bộ phân tích vào mỗi lượt chat hoặc để nó chặn phản hồi voice.
- Dataset/training/evaluation tách khỏi đường hội thoại. Chưa chọn thêm database,
  broker, scheduler hoặc dịch vụ cloud chỉ từ bản ý tưởng này.
- Dữ liệu hội thoại, ảnh mặt và embedding giữ ngoài Git; repo chỉ lưu thiết kế, rubric
  và mẫu giả lập. Phân tích/sửa/xóa cần đi theo đúng phạm vi dữ liệu của đối tượng.
- Một lượt tự đánh giá có thể lặp lại sai sót của model sinh; cần test độc lập và
  phản hồi người dùng trước khi coi đề xuất là cải thiện đã được xác nhận.

## 6. Hướng nghiên cứu phù hợp

Các nguồn dưới đây đã được đọc trong trao đổi ngày 2026-11-23. Đây là hướng tham khảo,
chưa phải dependency được duyệt hoặc recipe chạy ngay trên stack Kafka.

| Nguồn | Loại và giá trị nên học | Giới hạn khi áp dụng |
|---|---|---|
| [ToMnet](https://proceedings.mlr.press/v80/rabinowitz18a.html) | Mô hình học cách dự đoán đặc điểm/hành vi agent từ quan sát | Nghiên cứu gốc dùng gridworld; không phải model companion tải về dùng ngay |
| [AutoToM](https://arxiv.org/abs/2502.15676) | Framework LLM + Bayesian inverse planning; điều chỉnh mô hình giả thuyết về mục tiêu/niềm tin | Cần biểu diễn tình huống và phép kiểm phù hợp; chưa benchmark Kafka |
| [InCharacter](https://aclanthology.org/2024.acl-long.102/) | Đánh giá personality fidelity bằng phỏng vấn agent và thang đo | Bổ sung kiểm tra hành vi; không tự chứng minh nhận định là nguyên nhân nội tại |
| [Self-Refine](https://selfrefine.info/) | Vòng tạo kết quả → feedback → sửa kết quả, không cần cập nhật weights | Không đồng nghĩa học bền vững xuyên phiên hoặc tự chấm luôn đúng |
| [Persona Vectors](https://www.anthropic.com/research/persona-vectors) | Theo dõi/can thiệp mẫu activation liên quan tới một số đặc tính model | Nhánh chuyên sâu cần truy cập activation; chưa xác minh hỗ trợ Qwen3.5-9B Q4/Ollama |

Ưu tiên PoC phân tích từ log và đối chứng hành vi trước. Persona Vectors là nhánh
hoãn lại; không đổi model/serving stack chỉ để thêm nó.

## 7. Bài học từ bốn repo companion đã review

Review tĩnh tại snapshot ngày 2026-11-23; không chạy app hoặc training:

- [Biscuit / Fine-Tuning-Guide](https://github.com/Programming-from-A-to-Z/Fine-Tuning-Guide/tree/24229ee536f4ab1d585c4088f89f42085cee6916):
  học chuẩn bị dữ liệu và lưu mẫu bị loại. Bộ Biscuit có 90 train/10 valid; 6 câu hỏi
  valid trùng prompt train sau lowercase/gộp khoảng trắng, không trùng toàn record.
  Cần chia theo tình huống/cuộc hội thoại, không dùng số mẫu này làm ngưỡng đảm bảo.
- [OpenCharacterTraining](https://github.com/maiush/OpenCharacterTraining/tree/d1da9f03628cb4c5482ba2e494a7cba33bcd5818):
  học constitution, SFT/DPO và rubric. Teacher=chosen không tự đảm bảo chất lượng;
  recipe/model mặc định không phải Qwen3.5-9B trên GPU 16GB.
- [Neuro](https://github.com/kimjammer/Neuro/tree/5e4b4241c41bb40983aee2cb60d65d6bb481842b):
  học ranh giới runtime/speech/memory. Source gửi token tới dashboard nhưng chờ full
  text mới giao sang TTS; chưa giải sẵn ngắt lời tự động xuyên pipeline.
- [AI Buddy](https://github.com/theankitdash/Interactive-Multimodal-AI-Buddy-An-AI-Companion-for-Real-Time-Emotion-Aware-Conversations/tree/0e2e13c0d8122e8fa3611a4553408a8feb8bba6f):
  tham khảo face profile, tách media/cognition và feedback records. Review tĩnh phát
  hiện lỗi SQL export DPO và cách ghép cặp thiếu cùng prompt/user; không lấy nguyên
  vòng “continuous learning” làm nền.

Không đưa code/dataset của các repo vào Kafka từ bản ý tưởng. Trước khi nhận dependency
cần kiểm license, tài nguyên, API và khả năng thay thế theo Project Master.

## 8. Lộ trình đề xuất và điều kiện hoàn thành

| Bước | Phạm vi | Dấu hiệu hoàn thành |
|---|---|---|
| D0 — Baseline | Companion text theo C0; rubric và tập tình huống tiếng Việt tách riêng | Tái hiện được input/context/output và các phiên bản |
| D1 — Analyzer đọc log | Mẫu giả lập rồi log được chọn; báo cáo quan sát/giả thuyết/phản chứng | Dẫn đúng turn, không bịa bằng chứng, biết báo chưa đủ dữ liệu |
| D2 — Memory và feedback | Nhớ/sửa/xóa theo C1; gắn lời sửa đúng phản hồi; thử curriculum A/B | Đọc lại đúng sau restart; đo được lỗi lặp lại trên tình huống mới |
| D3 — Candidate persona | Dataset được kiểm, recipe khả thi, đánh giá và quay lại baseline | Có cải thiện ở phép kiểm giữ lại; báo cả hồi quy, chi phí và độ trễ |

Các bước D là lộ trình nghiên cứu nhánh này, không thay các mốc C0–C4 của thiết kế
companion. Không mở tính năng voice/face/tool chỉ để phục vụ phép phân tích đầu tiên.
Chưa có kết quả đo hoặc phần trăm cải thiện được cam kết.

## 9. Các quyết định còn mở

- Phân tích Kafka, nhân vật tham chiếu hay người dùng là use case đầu tiên?
- Bộ đặc trưng nào thật sự hữu ích: cách xưng hô, mức chủ động, hỏi lại, đồng thuận
  quá mức, tiếp thu sửa sai, độ nhất quán hoặc quy tắc lựa chọn hành động?
- Face recognition có cần ở PoC hay chỉ profile local?
- Thu dữ liệu nào, lưu bao lâu, khi nào phân tích và người dùng sửa nhận định ra sao?
- Rubric, tập kiểm tra và điều kiện nhận candidate là gì?
- Nếu thử fine-tune 9B: recipe nào đã đo phù hợp tài nguyên? Chưa suy từ serving Q4
  sang khả năng train và chưa chọn GPU/cloud training.

**Liên quan:** [Project Master](PROJECT_MASTER.md) · [Kho ý tưởng](IDEA_BACKLOG.md) ·
[Thiết kế companion](KAFKA_COMPANION_DESIGN.md) ·
[Nghiên cứu training](COMPANION_TRAINING_RESEARCH.md).
