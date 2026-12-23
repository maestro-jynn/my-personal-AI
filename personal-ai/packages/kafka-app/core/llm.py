import logging
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

from config import MODEL_NAME, TEMPERATURE, MAX_HISTORY
from character.kafka import PERSONA_VERSION, get_system_prompt

logger = logging.getLogger(__name__)


class KafkaLLM:
    def __init__(self):
        """Khởi tạo mô hình Kafka."""
        self.llm = ChatOllama(
            model=MODEL_NAME,
            temperature=TEMPERATURE,
            num_ctx=8192,
        )
        self.messages = [SystemMessage(content=get_system_prompt())]

    def chat(self, user_input: str) -> str:
        """Gửi tin nhắn và nhận phản hồi từ Kafka."""
        self.messages.append(HumanMessage(content=user_input))
        if len(self.messages) > MAX_HISTORY * 2 + 1:
            self.messages = [self.messages[0]] + self.messages[-(MAX_HISTORY * 2):]

        response = self.llm.invoke(self.messages)
        metadata = getattr(response, "response_metadata", {}) or {}
        # Ollama metadata keys, when exposed by the installed langchain-ollama version.
        telemetry = {
            key: metadata.get(key)
            for key in ("load_duration", "prompt_eval_count", "eval_count")
            if metadata.get(key) is not None
        }
        if telemetry:
            logger.info(
                "ollama_response model=%s persona_version=%s metadata=%s",
                MODEL_NAME, PERSONA_VERSION, telemetry,
            )

        content = str(response.content)
        self.messages.append(AIMessage(content=content))
        return content

    def clear_history(self):
        """Xóa toàn bộ lịch sử chat, chỉ giữ system prompt."""
        self.messages = [SystemMessage(content=get_system_prompt())]

    def get_history_length(self):
        return len(self.messages)
