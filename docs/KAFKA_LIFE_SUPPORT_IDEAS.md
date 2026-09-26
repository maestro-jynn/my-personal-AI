# Kafka — Ý tưởng hỗ trợ cuộc sống (brainstorm sống)

File này được một loop nghiên cứu mở rộng dần. Mỗi vòng thêm ý tưởng MỚI về những
gì Kafka (trợ lý AI cá nhân giọng nói) có thể làm để hỗ trợ cuộc sống người dùng.
Mỗi ý tưởng ghi: tên · mô tả · khớp lớp kiến trúc nào (persona/memory/tool-MCP/
cron/DRWF) · ranh giới an toàn nếu có.

Nguyên tắc: gợi ý thực tế, khớp kiến trúc đã có; nêu ranh giới khi chạm tài chính,
sức khỏe, riêng tư; KHÔNG đề xuất bất cứ gì cần xâm nhập hệ thống của người/bên khác.

---

## Nhóm ý tưởng (mở rộng dần)

_(loop sẽ thêm bên dưới, không trùng lặp)_

### A. Quản lý thời gian & lịch

1. **Daily brief buổi sáng** — Kafka đọc tóm tắt ngày: lịch hôm nay, việc ưu tiên,
   nhắc deadline. *Lớp:* cron (scheduler tự xây) + memory + persona. *Ranh giới:* chỉ đọc lịch
   người dùng cấp quyền, không tự tạo/xoá sự kiện khi chưa xác nhận.
2. **Sắp lịch bằng hội thoại tự nhiên** — "Kafka, xếp cho tôi 1 tiếng học tối nay" →
   Kafka tìm ô trống, đề xuất, chờ xác nhận rồi mới ghi. *Lớp:* MCP (Calendar) +
   intent router. *Ranh giới:* thao tác ghi lịch luôn cần người xác nhận (như các
   công cụ Reclaim/Motion nhưng ở dạng voice-first).
3. **Bảo vệ giờ tập trung (focus time)** — Kafka nhắc/khoá các block deep-work, dời
   việc lặt vặt ra ngoài. *Lớp:* cron + memory (học thói quen). *Ranh giới:* chỉ gợi ý,
   không tự từ chối lời mời họp thay người dùng.

### B. Quản lý thông tin & ghi chú

1. **Ghi chú bằng giọng nói tức thì** — "Kafka, ghi lại: ý tưởng X" → lưu vào memory,
   tự gắn thẻ/phân loại, tìm lại sau bằng câu hỏi tự nhiên. *Lớp:* memory (mem0) +
   persona. *Ranh giới:* dữ liệu ở local, không đẩy lên đâu khi chưa cho phép.
2. **Hỏi-đáp trên tài liệu của bạn** — nạp PDF/ghi chú/tài liệu vào knowledge base,
   Kafka trả lời "tài liệu này nói gì về Y". *Lớp:* RAG/memory + MCP (filesystem).
   *Ranh giới:* chỉ đọc file người dùng chỉ định.
3. **Bắt & sắp xếp bookmark/link** — như cách bạn đang lưu repo GitHub: nói link →
   Kafka lưu, phân loại theo chủ đề, nhắc lại khi liên quan. *Lớp:* memory + cron.
   *Ranh giới:* không tự truy cập nội dung sau đăng nhập của bên thứ ba.

### C. Sức khỏe & thói quen

1. **Theo dõi thói quen (habit tracker) bằng giọng nói** — "Kafka, tôi tập rồi" →
   ghi nhận, thống kê chuỗi ngày, nhắc khi bỏ lỡ. *Lớp:* memory + cron. *Ranh giới:*
   gợi ý động viên, không phải chương trình tập luyện y khoa.
2. **Nhắc uống thuốc / lịch khám** — nhắc theo giờ, xác nhận đã uống. *Lớp:* cron +
   memory. *Ranh giới:* CHỈ nhắc theo lịch người dùng tự đặt; KHÔNG kê đơn, không
   tư vấn liều — vấn đề thuốc/bệnh → gặp bác sĩ.
3. **Nhật ký tâm trạng & phản tư** — cuối ngày Kafka hỏi "hôm nay thế nào?", ghi lại,
   theo thời gian nhận ra xu hướng. *Lớp:* memory + persona + cron. *Ranh giới:* lắng
   nghe & phản tư, KHÔNG chẩn đoán tâm lý; dấu hiệu nghiêm trọng → khuyến khích tìm
   chuyên gia.

### D. Học tập & phát triển bản thân

1. **Gia sư cá nhân theo chủ đề** — Kafka giải thích khái niệm ở mức bạn chọn, ra bài
   nhỏ, kiểm tra hiểu. Nhớ điểm yếu để quay lại. *Lớp:* memory + persona (+ DRWF nếu
   cần lộ trình học có kiểm tra). *Ranh giới:* nội dung học chung, không thay chứng chỉ.
2. **Spaced repetition bằng giọng nói** — Kafka hỏi lại kiến thức cần ôn theo lịch
   giãn cách (như Anki nhưng đàm thoại). *Lớp:* cron + memory. *Ranh giới:* —.
3. **Tóm tắt & đào sâu tài liệu học** — nạp bài giảng/paper → Kafka tóm tắt, hỏi lại
   để kiểm tra, gợi mở câu hỏi. *Lớp:* RAG/memory + MCP (filesystem). *Ranh giới:* chỉ
   xử lý tài liệu người dùng cung cấp.

### E. Tài chính cá nhân (quản lý chi tiêu — khác MCP giao dịch #12)

1. **Ghi chi tiêu bằng giọng nói** — "Kafka, tiêu 50k ăn trưa" → ghi, phân loại, tổng
   hợp cuối tuần/tháng. *Lớp:* memory + cron. *Ranh giới:* chỉ ghi nhận & thống kê,
   KHÔNG phải lời khuyên tài chính.
2. **Cảnh báo ngân sách** — đặt hạn mức theo nhóm (ăn uống, giải trí...), Kafka nhắc
   khi sắp vượt. *Lớp:* memory + cron. *Ranh giới:* thông tin, không tự điều chỉnh tài
   khoản/ngân hàng.
3. **Nhắc hoá đơn định kỳ** — nhắc ngày đóng tiền nhà/điện/subscription trước hạn.
   *Lớp:* cron + memory. *Ranh giới:* CHỈ nhắc; không tự thanh toán khi chưa có cơ chế
   xác nhận rõ ràng (giống lộ trình theo phase của MCP giao dịch).
