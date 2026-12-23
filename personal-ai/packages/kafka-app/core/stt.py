"""
STT (Speech-to-Text) - chuyen giong noi thanh van ban bang faster-whisper.

Thiet ke theo cung phong cach core/tts.py:
- Import linh hoat: neu thieu faster-whisper / pyaudio, is_ready=False
  (khong crash toan bo chuong trinh).
- Config-driven: doc tu config.STT_* (xem .env.example).
- Model tu dong tai ve HuggingFace cache lan dau tien chay.
"""

import sys
import os
import queue
import threading

# Windows console mac dinh (cp1252) khong in duoc emoji/dau tieng Viet.
# Ep stdout ve UTF-8 ngay tu dau de cac print ben duoi khong crash.
if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

import config

try:
    import numpy as np
    import sounddevice as sd
    from faster_whisper import WhisperModel
    print("[STT] faster-whisper + sounddevice OK")
except Exception as e:
    # Khong dung emoji o day: console Windows mac dinh (cp1252) khong in duoc
    print(f"[STT] Loi Import: {e}")
    np = None
    sd = None
    WhisperModel = None


class KafkaSTT:
    def __init__(self):
        self.is_ready = False
        self.model = None
        self.sample_rate = config.STT_SAMPLE_RATE
        self.load_model()

    def load_model(self):
        """Nap model Whisper. Model tu dong tai ve cache lan dau."""
        if WhisperModel is None:
            print("⚠️ STT chưa sẵn sàng: thiếu faster-whisper (pip install faster-whisper)")
            return
        try:
            self.model = WhisperModel(
                config.STT_MODEL,
                device=config.STT_DEVICE,
                compute_type=config.STT_COMPUTE_TYPE,
            )
            self.is_ready = True
            print(f"✨ STT đã sẵn sàng (model: {config.STT_MODEL}, device: {config.STT_DEVICE})")
        except Exception as e:
            print(f"❌ Lỗi nạp STT model: {e}")

    def transcribe_file(self, wav_path: str) -> str:
        """Nhan dien giong noi tu file WAV. Tra ve van ban."""
        if not self.is_ready:
            return ""
        try:
            segments, _ = self.model.transcribe(
                wav_path,
                language=config.STT_LANGUAGE,
                vad_filter=config.STT_VAD,
            )
            return " ".join(seg.text.strip() for seg in segments).strip()
        except Exception as e:
            print(f"❌ Lỗi transcribe: {e}")
            return ""

    @staticmethod
    def _to_model_audio(audio_np, sample_rate: int):
        """faster-whisper expects mono float audio at 16 kHz."""
        if sample_rate <= 0:
            raise ValueError("sample_rate must be positive")
        if sample_rate == 16000 or audio_np.size == 0:
            return audio_np.astype(np.float32, copy=False)
        duration = audio_np.size / sample_rate
        target_size = max(1, round(duration * 16000))
        source_positions = np.arange(audio_np.size, dtype=np.float32)
        target_positions = np.linspace(0, audio_np.size - 1, target_size, dtype=np.float32)
        return np.interp(target_positions, source_positions, audio_np).astype(np.float32)

    def transcribe_bytes(self, audio: bytes, sample_rate: int) -> str:
        """Nhan dien tu buffer audio (int16 PCM), resample ve 16 kHz neu can."""
        if not self.is_ready:
            return ""
        try:
            audio_np = np.frombuffer(audio, dtype=np.int16).astype(np.float32) / 32768.0
            audio_np = self._to_model_audio(audio_np, sample_rate)
            segments, _ = self.model.transcribe(
                audio_np,
                language=config.STT_LANGUAGE,
                vad_filter=config.STT_VAD,
            )
            return " ".join(seg.text.strip() for seg in segments).strip()
        except Exception as e:
            print(f"❌ Lỗi transcribe bytes: {e}")
            return ""

    def listen_once(self, duration: float = 5.0, device=None) -> str:
        """Ghi am tu mic trong `duration` giay, roi nhan dien.

        Tra ve van ban (chuoi rong neu khong nhan dien duoc gi).
        """
        if not self.is_ready or sd is None:
            return ""
        try:
            audio = sd.rec(
                int(duration * self.sample_rate),
                samplerate=self.sample_rate,
                channels=1,
                dtype="int16",
                device=device,
            )
            sd.wait()
            audio_np = audio.flatten().astype(np.float32) / 32768.0
            audio_np = self._to_model_audio(audio_np, self.sample_rate)
            segments, _ = self.model.transcribe(
                audio_np,
                language=config.STT_LANGUAGE,
                vad_filter=config.STT_VAD,
            )
            return " ".join(seg.text.strip() for seg in segments).strip()
        except Exception as e:
            print(f"❌ Lỗi ghi âm/nhận diện: {e}")
            return ""

    def listen_loop(self, on_text, wake_phrase: str | None = None,
                    device=None, sample_window: float = 1.0):
        """Lang nghe lien tuc tu mic. Moi khi co van ban, goi on_text(text).

        Neu wake_phrase duoc cung cap, chi goi on_text khi cau noi chua
        wake_phrase (vi du "Kafka"). Chay blocking - goi trong thread rieng.
        """
        if not self.is_ready or sd is None:
            return
        q: queue.Queue = queue.Queue()
        # sounddevice stream call theo block nho; moi block dua vao queue
        def _callback(indata, frames, time_info, status):
            q.put(indata.copy())

        try:
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=1,
                dtype="int16",
                device=device,
                callback=_callback,
            ):
                buffer = b""
                while True:
                    block = q.get()
                    buffer += block.tobytes()
                    # Cu moi ~sample_window giay, thu nhan dien mot doan
                    if len(buffer) >= int(self.sample_rate * sample_window) * 2:
                        text = self.transcribe_bytes(buffer, self.sample_rate)
                        buffer = b""
                        if text and (wake_phrase is None or wake_phrase.lower() in text.lower()):
                            on_text(text)
        except KeyboardInterrupt:
            pass
        except Exception as e:
            print(f"❌ Lỗi listen_loop: {e}")


if __name__ == "__main__":
    stt = KafkaSTT()
    if not stt.is_ready:
        print("STT chưa sẵn sàng.")
        sys.exit(1)
    # Test: ghi am 5 giay roi in ket qua
    text = stt.listen_once(duration=5.0)
    print(f"Bạn nói: {text}")
