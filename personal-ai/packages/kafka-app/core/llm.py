from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

from config import MODEL_NAME, TEMPERATURE, MAX_HISTORY
from character.kafka import get_system_prompt


class KafkaLLM:
    def __init__(self):
        """Khởi tạo mô hình Kafka"""
        self.llm = ChatOllama(
            model=MODEL_NAME,
            temperature=TEMPERATURE,
            num_ctx=8192,           # Context length
        )
        
        # Khởi tạo lịch sử chat với system prompt
        self.messages = [
            SystemMessage(content=get_system_prompt())
        ]

    def chat(self, user_input: str) -> str:
        """Gửi tin nhắn của người dùng và nhận phản hồi từ Kafka"""
        
        # Thêm tin nhắn của người dùng vào lịch sử
        self.messages.append(HumanMessage(content=user_input))
        
        # Giới hạn độ dài lịch sử để tránh vượt quá context
        if len(self.messages) > MAX_HISTORY * 2 + 1:
            self.messages = [self.messages[0]] + self.messages[-(MAX_HISTORY * 2):]
        
        # Gọi Ollama để sinh phản hồi
        response = self.llm.invoke(self.messages)
        # ChatOllama co the tra content dang list (khi dung tool/structured
        # output) -> luon ep ve str de khong lam vo history va ham tra ve
        content = str(response.content)

        # Lưu phản hồi của AI vào lịch sử
        self.messages.append(AIMessage(content=content))

        return content

    def clear_history(self):
        """Xóa toàn bộ lịch sử chat, chỉ giữ system prompt"""
        self.messages = [
            SystemMessage(content=get_system_prompt())
        ]

    def get_history_length(self):
        """Trả về số lượng tin nhắn hiện tại trong lịch sử"""
        return len(self.messages)