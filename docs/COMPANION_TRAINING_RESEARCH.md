# Kafka — Nghiên cứu huấn luyện AI companion / persona
Ngày kiểm tra: 2026-11-19. Ba nhánh nghiên cứu: hướng dẫn training/model support,
paper/repo persona, thực nghiệm fine-tune chat riêng. Không cài phần mềm, không
tải dữ liệu riêng hoặc bắt đầu training. Không xác nhận runtime trên PC của người dùng.

## 1. Kết luận
Có nhiều nguồn thực sự fine-tune model hội thoại/tính cách. Không đồng nhất chúng
với prompt + RAG, ghép voice pipeline hoặc fine-tune TTS.
Dữ liệu ít có thể dùng cho thí nghiệm hẹp, nhưng không đủ căn cứ kết luận trước
rằng Kafka sẽ học tốt hay thất bại. Chưa có dữ liệu cá nhân để kiểm kê/đánh giá.

Qwen3.5-9B vẫn là model phục vụ companion đã chọn. Việc train persona cho9B là quyết
định kỹ thuật riêng, không suy từ việc chạy GGUF Q4 vừa16GB. Không tự đổi sang4B,
thuê GPU hoặc chuyển dữ liệu lên cloud chỉ từ kết quả nghiên cứu này.

## 2. Nguồn nên đọc trước

### A. Fine-Tuning Guide — Programming from A to Z
https://github.com/Programming-from-A-to-Z/Fine-Tuning-Guide
https://github.com/Programming-from-A-to-Z/Fine-Tuning-Guide/blob/main/make-a-dataset.md
Hướng dẫn thực hành nhân vật Biscuit với SmolLM2-360M-Instruct,90 hội thoại train
và10 validation; có dataset, script tạo/chuyển dữ liệu, Unsloth Studio, so sánh
model gốc cùng prompt và export Ollama. Đây là ví dụ nhỏ để học quy trình, không
chứng minh90 hội thoại đủ cho Kafka tiếng Việt hoặc Qwen9B.
Mẫu Biscuit sinh bằng Qwen3 rồi người viết lọc; có cả các mẫu bị loại và lý do.
Phần chạy browser có bước upload Hub, không bắt buộc để train/chạy local.

### B. Open Character Training
https://github.com/maiush/OpenCharacterTraining
https://arxiv.org/abs/2511.01689
Nguồn sát mục tiêu tính cách nhất: viết constitution, sinh teacher chosen/student
rejected để DPO; sinh introspection và hội thoại tự tương tác10 lượt cho SFT.
Có script đánh giá preference, robustness, coherence và năng lực chung;11 persona.
Các base đã công bố gồm Llama3.1-8B,Qwen2.5-72B,Gemma3-4B; không phải cấu hình
Qwen3.5-9B chạy ngay. CodeMIT; license model/dữ liệu đi kèm kiểm riêng.
Học cách mô tả persona/đánh giá trước; không cần dựng toàn bộ DPO ở pilot đầu tiên.

### C. Unsloth — fine-tune rồi chạy Ollama
https://unsloth.ai/docs/get-started/fine-tuning-llms-guide/tutorial-how-to-finetune-llama-3-and-use-in-ollama
Bài từng bước có notebook: nạp model, LoRA/QLoRA, dataset, train, export.
Học vòng đời adapter→model phục vụ, nhưng ví dụ Llama3 không phải recipe tương thích
Qwen3.5 chỉ bằng thay tên. Colab là xử lý dữ liệu ngoài máy.

### D. Hướng dẫn đúng họ Qwen3.5
https://unsloth.ai/docs/models/qwen3.5/fine-tune
https://docs.axolotl.ai/docs/models/qwen3.5.html
Nguồn triển khai phải ưu tiên khi train model đã chọn. Unsloth hỗ trợ text/vision,
khuyến nghị Transformers5, ghi9B bf16LoRA khoảng22GB và4B khoảng10GBVRAM.
Trang hiện cảnh báo không khuyến nghị4bitQLoRA cho Qwen3.5 vì quantization
differences; có inlinecomment ít chặt hơn, nên không suy rằng mọi cấu hình16GB đều
bất khả thi. Chưa xác minh được recipe9B16GB ổn định.
Axolotl có9BLoRA support nhưng ô peakVRAM chưa có số, không dùng làm bằng chứng16GB.
Không train trực tiếp GGUF Q4 đang dùng Ollama theo các hướng dẫn này.

### E. Datasets, SFT và preference tuning
https://unsloth.ai/docs/get-started/fine-tuning-llms-guide/datasets-guide
https://huggingface.co/docs/trl/sft_trainer
https://huggingface.co/docs/trl/dpo_trainer
Học messages/ShareGPT, chat template, assistant-only loss và chosen/rejected.
Assistant-only masking cần template hỗ trợ mask đúng; phải kiểm tokenized samples.
DPO cần cặp lựa chọn có ý nghĩa, không tự biến mọi lịch sử chat thành preference data.
SFT trước, DPO chỉ thêm khi có mục tiêu/tín hiệu đánh giá rõ.

## 3. Paper/repo nhập vai, tham khảo thiết kế dữ liệu

- Character-LLM, official:
  https://github.com/choosewhatulike/trainable-agents
  Profile→trải nghiệm/cảnh→dialogue/protective scenes→SFT. Có train/eval scripts.
  Recipe lịch sử dùng8A100; tham khảo ý tưởng, không xem là tutorialGPU16GB.
  CodeApache2; dữ liệuCCBYNC4, kiểm license từng artifact.
- ChatHaruhi:
  https://github.com/LC1332/Chat-Haruhi-Suzumiya
  Có dữ liệu thoại nhân vật và notebook Qwen cũ; dự án cũng có RAG nên phải tách
  phần nào training, phần nào retrieval. Không phải Qwen3.5/Vietnamese drop-in.
- RoleLLM:
  https://github.com/InteractiveNLP-Team/RoleLLM-public
  https://aclanthology.org/2024.findings-acl.878/
  Role profiles, synthetic instructions, role-conditioned tuning và benchmark.
  Chưa xác minh recipe training runnable trong repo công khai ở lần khảo sát này;
  ưu tiên làm nguồn phương pháp/dữ liệu, không hứa copy/paste train được.

- persona-dialogue/Pygmalion:
  https://github.com/SaralindAleph/persona-dialogue
  Ví dụ cũ có prepare_dataset.py/lora_finetune.py, tác giả thử80/380dòngthoại.
  Học ý tưởng ngữ cảnh và chọn lượt đáp; không copy trainer GPT-J/Pygmalion lênQwen3.5.

## 4. Thực nghiệm dùng chat riêng

| Nguồn | Pipeline và bằng chứng | Giới hạn |
|---|---|---|
| https://github.com/kinggongzilla/whatsapp-ai-clone | WhatsApp→ShareGPT→torchtune QLoRA→chat;Llama3-8B/Mistral7B; tác giả chạy3090, báo khoảng16GB choLlama3QLoRA4K | Recipe/fork cũ,English-first;16GB là số củaLlama3,không phảiQwen3.5 |
| https://github.com/obattisha/omargpt | ChatGPT/Messenger/WhatsApp→khoảng33Kexamples→Llama3.1-8BQLoRA→GGUF/Ollama;A10040GBColab | Không chứng minh16GB; optionalconstitution generator gọiClaude, có uploadHub |
| https://github.com/UjjwalCoderDTU/personal-llm-finetuning | Qwen2.5-3B,NF4QLoRA,T4Kaggle,164pairs,cópreprocess/train/inference | Tác giả ghi kết quả còn sai ngữ pháp/không nhất quán; demo quy trình,chưaproduction |
| https://github.com/NotYuSheng/Doppelganger | LLaMA-FactoryLoRA,selected-speaker loss;defaultQwen1.5-1.8Bsmoketest | Códataset engineering,không có số đoQwen9B5060Ti; auditendpoint có thểremote |
| https://github.com/DrewThomasson/Discord-llm-clone | Discord→speaker dataset→UnslothLoRA→inference;author12GBpresets | Model/recipe cũ/khác,không phảiQwen3.5-9B; chỉkiểm tài liệu/code,chưaexecute |

Các repo clone-user học lời của người được chọn. Kafka cần học các câu trả lời
companion mong muốn, không mặc nhiên học cách nhắn tin giống chủ máy.
Nguồn mới/recipe cũ đều phải kiểm dependencies, model class và quyền dữ liệu trước
khi dùng. Không cài các fork chỉ vì tên model hoặc hardware nghe tương tự.

## 5. Dataset đúng mục tiêu Kafka

- user = lời người dùng; assistant = câu trả lời Kafka đã được người dùng chọn/sửa.
- Nếu dữ liệu chỉ gồm lời của bạn, nó hữu ích để hiểu sở thích hoặc tạo câu hỏi,
  nhưng không tự cung cấp target phản hồi của Kafka.
- Lịch sử ChatGPT có thể cho ví dụ assistant, nhưng cần chọn/sửa để không train lại
  giọng trợ lý chung mà người dùng muốn thay đổi.
- Giữ hội thoại nhiều lượt, speaker identity, system/persona thống nhất và tình
  huống đa dạng; loại message trống, transcript lỗi, trùng lặp.
- Tách train/eval theo cuộc hội thoại hoặc tình huống trước khi tạo window; không
  chia ngẫu nhiên từng turn khiến cùng cuộc hội thoại lọt cả hai tập.
- Có thể dùng modellocal sinh bản nháp từ persona rồi người dùngduyệt; dữ liệu
  tổng hợp không tự tạo ra trải nghiệm thật hoặc sở thích chưa được xác nhận.
- Dữ liệu facts hay thay đổi giữ trongmemory; fine-tune ưu tiên cách phản ứng/giọng.
  Đây là khuyến nghị kiến trúc, không khẳng định weights không thể chứa knowledge.
- Chat riêng,dataset,adapter,mergedweights vàlogs không đưa lênrepocông khai.
  Cloud/Colab/API teacher chỉ dùng khi người dùng chọn; chưa có quyền uploaddata.

## 6. Thí nghiệm đề xuất, chưa bắt đầu

1. Viết persona Kafka bằng tiếngViệt và bộ tình huống kiểm tra chưa dùng train.
2. Kiểm kê data thật; tạo tập nhỏ các câu trả lời mong muốn.
3. So sánh Qwen9B+prompt+memory với adapter sau train dưới cùng điều kiện.
4. Nếu bắt buộc train local16GB, có thể thử4B nhỏ để học quy trình; điều này không
   đổi model9B serving đãchốt. Adapter4B không gắn trực tiếp sang9B.
5. Nếu giữ đúng9B, cần recipe đã đo hoặcGPUtraininglớnhơn; có thể trainởmáykhác
   rồi mang kết quả vềchạylocal. Không giảđịnh người dùng muốn thuê/cloud.
6. Đánh giá tiếngViệt,đa lượt,giữvai,độđồngthuậnquámức,lặp câu,khả năng nói
   “khôngbiết”,memorygrounding và hồi quy coding/tool. Kiểm lại sauquantization.
7. Chỉ nhận checkpoint khi cải thiện tình huống chưa thấy; loss train giảm không
   chứng minh companion tốt hơn.

Không có ngưỡng20/90/200/1000mẫu bảođảmchấtlượng. Ví dụ90hộithoại và164pairs ở
các dự án khác cho kết quả khác nhau, không dùng để suy lượngdata đủchoKafka.

## 7. Điều cần sửa trong hiểu biết trước đây

“Data ít nên không train companion được” là kết luận quá rộng.
“Chạy9BQ4trên16GB nên train9BLoRA cũng vừa” cũng không có căn cứ.
Có thể cá nhân hóa bằng fine-tune model có sẵn, kết hợp memoryvàvoicepipeline.
Đây không phải pretraining từđầu hoặc bằng chứng tái tạo đượcNeuro-samagốc.

Liên quan: [Kafka Companion Design](KAFKA_COMPANION_DESIGN.md),
[Backlog persona19](IDEA_BACKLOG.md), [Hardware](HARDWARE_PLAN.md).
