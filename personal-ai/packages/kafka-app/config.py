from dotenv import load_dotenv
import os

load_dotenv()

# ==================== CẤU HÌNH CHUNG ====================

# Đọc từ .env (nếu có), fallback về mặc định bên dưới
MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5:14b")   # llama3.2:11b, phi4, gemma2:27b...
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.85"))
MAX_HISTORY = int(os.getenv("MAX_HISTORY", "15"))     # Số lượt hội thoại tối đa giữ trong bộ nhớ

CHARACTER_NAME = os.getenv("CHARACTER_NAME", "Kafka")
USER_NAME = os.getenv("USER_NAME", "Hiiru")

# ==================== PATH & FOLDERS ====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ==================== VOICE (TTS / RVC) ====================
# RVC_ROOT phai tra ve duong dan that tren may ban; vi du:
#   Windows: C:\Users\<ten>\Desktop\RVC_Portable\...
# Neu de trong, TTS se tu dong bo qua RVC va chi dung giong Piper goc.
RVC_ROOT = os.getenv("RVC_ROOT", "").strip()
RVC_DEVICE = os.getenv("RVC_DEVICE", "cuda")
# Ten file weight .pth trong <RVC_ROOT>/assets/weights/ (vi du: KafkaJP.pth)
RVC_WEIGHTS = os.getenv("RVC_WEIGHTS", "KafkaJP.pth")
# So thu tu thiet bi phat am thanh (xem bang 'python -m sounddevice'). Neu
# de -1, sounddevice se dung thiet bi mac dinh cua he thong.
AUDIO_DEVICE = int(os.getenv("AUDIO_DEVICE", "-1"))
# Duong dan model TTS Piper tieng Viet
TTS_MODEL_PATH = os.getenv(
    "TTS_MODEL_PATH",
    os.path.join(BASE_DIR, "models", "tts", "vi_VN-vais1000-medium.onnx"),
)

# ==================== VOICE INPUT (STT) ====================
# Model Whisper cho nhan dien giong noi. "small" can bang toc do/do chinh xac,
# "medium" chinh xac hon nhung cham hon. Ten theo HuggingFace (Systran/faster-whisper-*).
STT_MODEL = os.getenv("STT_MODEL", "small")
STT_DEVICE = os.getenv("STT_DEVICE", "cpu")       # "cuda" neu co GPU NVIDIA
STT_COMPUTE_TYPE = os.getenv("STT_COMPUTE_TYPE", "int8")  # "float16" can GPU
STT_LANGUAGE = os.getenv("STT_LANGUAGE", "vi") or None    # "en", "vi", hoac None
STT_VAD = os.getenv("STT_VAD", "true").lower() == "true"  # loc bo khoang lang
STT_SAMPLE_RATE = int(os.getenv("STT_SAMPLE_RATE", "16000"))
# Tu khoa danh thuc (vi du "kafka") - neu set, chi phan hoi khi nghe thay tu nay
WAKE_PHRASE = os.getenv("WAKE_PHRASE", "").strip() or None
