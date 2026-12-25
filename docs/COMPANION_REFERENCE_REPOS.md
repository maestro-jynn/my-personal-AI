# Kafka Companion — GitHub reference catalog

Mục đích của danh sách này là chỉ ra các dự án mã nguồn mở có thể đọc để tham khảo pattern khi xây Kafka. Đây không phải danh sách dependency bắt buộc, đánh giá chất lượng hay bằng chứng Kafka đã đạt năng lực tương ứng. Trước khi dùng code hoặc model asset, cần tự kiểm tra license, tình trạng bảo trì, quyền riêng tư và độ phù hợp với thiết kế local-first.

## Persona và hành vi nhân vật

| Dự án | Phase | Có thể tham khảo | Giới hạn |
|---|---|---|---|
| [OpenCharacterTraining](https://github.com/maiush/OpenCharacterTraining) | 0 | Cách tổ chức mô tả nhân vật, dữ liệu và huấn luyện character | Tham khảo cấu trúc; Kafka giữ persona riêng, không sao chép lời thoại hoặc dữ liệu cá nhân |
| [Mirrai](https://github.com/Ch1rpys/Mirrai) | 0, 4 | Cách tách lớp persona và một số ý tưởng cho hành vi companion chủ động | Không mặc định rằng mọi hành vi của repo phù hợp với quy ước consent của Kafka |

## Kiến trúc companion và điều phối hội thoại

| Dự án | Phase | Có thể tham khảo | Giới hạn |
|---|---|---|---|
| [Neuro](https://github.com/kimjammer/Neuro) | 2, 6 | Một ví dụ cộng đồng về companion local được chia thành các phần như model, STT/TTS và memory | Đây là dự án recreation, không phải mã nguồn hay kiến trúc nội bộ của Neuro-sama; không dùng nó để khẳng định Kafka tương đương Neuro |
| [AIRI](https://github.com/moeru-ai/airi) | 2, 6–7 | Cấu trúc ứng dụng companion, tích hợp nhiều thành phần và luồng tương tác | Đọc các module liên quan; không cần nhận toàn bộ stack hoặc phạm vi streaming/game/avatar |
| [AIRI web realtime voice chat example](https://github.com/proj-airi/webai-example-realtime-voice-chat) | 6 | Ví dụ gọn để khảo sát pipeline voice realtime và quản lý vòng hội thoại | Dùng để tham khảo ý tưởng; kiểm tra backend, license và khả năng chạy local trước khi áp dụng |

## Chủ động và tiến trình nền

| Dự án | Phase | Có thể tham khảo | Giới hạn |
|---|---|---|---|
| [Opencrush](https://github.com/heloraai/Opencrush) | 4–5 | Mẫu companion có hoạt động nền/chủ động | Kafka chỉ gửi chủ động theo opt-in, quiet hours và giới hạn tần suất đã định |
| [Mirrai](https://github.com/Ch1rpys/Mirrai) | 0, 4–5 | Persona nhiều lớp và ý tưởng về companion chủ động | Phải kiểm tra từng hành vi theo chính sách không gây guilt, chiếm hữu hay níu kéo |

## Voice, STT/TTS và ngắt lời

| Dự án | Phase | Có thể tham khảo | Giới hạn |
|---|---|---|---|
| [Local Voice Assistant](https://github.com/ThePrakashV/local-voice-assistant) | 6 | Một đường local STT → Ollama → Piper để đối chiếu cách ghép các thành phần | Không coi cấu hình ngôn ngữ, độ trễ hoặc chất lượng giọng là đã phù hợp tiếng Việt/Kafka |
| [whisper-loop](https://github.com/aryeo0908/whisper-loop) | 6 | Ý tưởng vòng nghe liên tục, hủy lượt và xử lý ngắt lời | Cần kiểm chứng echo, false interruption và hành vi trên thiết bị của Kafka |
| [AIRI](https://github.com/moeru-ai/airi) | 6–7 | Tham khảo thêm quản lý audio và tích hợp voice trong companion | Chỉ lấy pattern phù hợp; đo riêng latency và tài nguyên trên PC đích |

## Cách dùng reference trong dự án Kafka

1. Đọc kiến trúc và license của đúng module cần dùng; không thêm dependency chỉ vì repo có tính năng đó.
2. Ghi rõ quyết định theo ba hướng: **Adopt** (dùng nguyên thành phần khi license và yêu cầu phù hợp), **Adapt** (chỉnh để khớp local-first/persona/safety), hoặc **Build** (tự triển khai khi cần quyền kiểm soát hoặc repo không phù hợp).
3. Gắn mỗi quyết định với phase, tiêu chí nghiệm thu và cách kiểm tra trên máy đích.
4. Giữ các tuyên bố về companion kiểu Neuro ở mức mục tiêu trải nghiệm hội thoại. Các repo tham khảo không chứng minh Kafka đã đạt chất lượng tương tự.

Các nguồn nghiên cứu về memory/evaluation như Mem0, Letta, LongMemEval, PERMA và OP-Bench được giữ trong [KAFKA_COMPANION_DESIGN.md](KAFKA_COMPANION_DESIGN.md); chúng không phải GitHub repo trong catalog này.
