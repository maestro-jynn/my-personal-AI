import sys
import os
import numpy as np
import scipy.io.wavfile as wav
from pathlib import Path
import inspect

# Windows console mac dinh (cp1252) khong in duoc emoji/dau tieng Viet.
# Ep stdout ve UTF-8 ngay tu dau de cac print ben duoi khong crash.
if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

import config

# --- CẤU HÌNH ĐƯỜNG DẪN HỆ THỐNG ---
BASE_DIR = Path(__file__).resolve().parent.parent
RVC_ROOT = Path(config.RVC_ROOT) if config.RVC_ROOT else None

# Neu co RVC_ROOT, them vao sys.path de import duoc RVC runtime
if RVC_ROOT is not None:
    paths = [
        str(RVC_ROOT),
        str(RVC_ROOT / "runtime" / "Lib" / "site-packages"),
        str(RVC_ROOT / "Lib" / "site-packages"),
    ]
    for p in paths:
        if p not in sys.path:
            sys.path.insert(0, p)

try:
    import sounddevice as sd
    from piper.voice import PiperVoice
    print("✅ Engine: Piper + sounddevice khởi động thành công")
except Exception as e:
    print(f"❌ Lỗi Import: {e}")
    sd = None
    PiperVoice = None

# RVC la tuy chon - neu thieu thu vien hoac RVC_ROOT trong, chi dung giong Piper
try:
    if RVC_ROOT is not None:
        from rvc_python.infer import RVCInference
        print("✅ RVC: đã sẵn sàng")
    else:
        RVCInference = None
except Exception as e:
    print(f"⚠️ RVC không khả dụng (sẽ dùng giọng Piper gốc): {e}")
    RVCInference = None


class KafkaTTS:
    def __init__(self):
        self.is_ready = False
        self.voice = None
        self.rvc_model = None
        self.rvc_enabled = RVCInference is not None
        self.tts_path = Path(config.TTS_MODEL_PATH)
        self.rvc_pth = (
            RVC_ROOT / "assets" / "weights" / config.RVC_WEIGHTS
            if RVC_ROOT is not None
            else None
        )
        self.load_models()

    def load_models(self):
        print("🔍 Đang nạp bộ não Kafka...")
        try:
            if PiperVoice is None:
                raise RuntimeError("piper chưa được cài (pip install piper-tts)")
            self.voice = PiperVoice.load(str(self.tts_path))
        except Exception as e:
            print(f"❌ Lỗi nạp Piper: {e}")
            return

        # RVC là optional — không để lỗi RVC làm hỏng toàn bộ TTS
        if self.rvc_enabled and self.rvc_pth is not None:
            try:
                self.rvc_model = RVCInference(device=config.RVC_DEVICE)
                # Dò tìm hàm nạp model
                for method in ["set_model", "load_model", "load_checkpoint"]:
                    if hasattr(self.rvc_model, method):
                        getattr(self.rvc_model, method)(str(self.rvc_pth))
                        break
                else:
                    raise RuntimeError("RVCInference không có hàm nạp model")
                print("✨ RVC model đã sẵn sàng!")
            except Exception as e:
                print(f"⚠️ Lỗi nạp RVC ({e}) — sẽ dùng giọng Piper gốc")
                self.rvc_model = None
                self.rvc_enabled = False

        self.is_ready = True
        print("✨ Hệ thống đã sẵn sàng!")

    def _speak_piper(self, text: str) -> bool:
        """Tạo và phát giọng Piper gốc. Tra ve True neu phat duoc."""
        try:
            audio_chunks = [
                np.array(c.audio_int16_array, dtype=np.int16)
                for c in self.voice.synthesize(text)
            ]
            raw_audio = np.concatenate(audio_chunks)
            sr = 22050
            sd.play(raw_audio, samplerate=sr, device=config.AUDIO_DEVICE if config.AUDIO_DEVICE >= 0 else None)
            sd.wait()
            return True
        except Exception as e:
            print(f"❌ Lỗi phát giọng Piper: {e}")
            return False

    def _rvc_output(self, input_file: str) -> str | None:
        """Chuyen giong bang RVC. Tra ve duong dan file dau ra, hoac None
        neu that bai (se fallback ve giong Piper)."""
        if not self.rvc_enabled or self.rvc_model is None:
            return None
        try:
            output_file = "temp_out.wav"
            # Lấy danh sách tham số mà hàm infer_file hỗ trợ
            sig = inspect.signature(self.rvc_model.infer_file)
            params = sig.parameters

            kwargs = {}
            if "input_path" in params:
                kwargs["input_path"] = input_file
            if "output_path" in params:
                kwargs["output_path"] = output_file

            # Kiểm tra tên tham số cho cao độ (pitch)
            if "pitch" in params:
                kwargs["pitch"] = 0
            elif "f0_up_key" in params:
                kwargs["f0_up_key"] = 0
            elif "f0_upkey" in params:
                kwargs["f0_upkey"] = 0

            self.rvc_model.infer_file(**kwargs)

            # Mot so version tra ve audio array thay vi ghi file -> xu ly ca 2
            if os.path.exists(output_file):
                return output_file
            print("⚠️ RVC không ghi ra file — dùng giọng Piper gốc")
            return None
        except Exception as e:
            print(f"⚠️ Lỗi RVC ({e}) — dùng giọng Piper gốc")
            return None

    def speak(self, text):
        if not self.is_ready:
            print("⚠️ TTS chưa sẵn sàng, bỏ qua.")
            return
        if not text or not text.strip():
            return
        try:
            print(f"🗣️ Kafka đang xử lý: '{text}'")

            # 1. Tạo giọng gốc Piper (luôn cần)
            audio_chunks = [
                np.array(c.audio_int16_array, dtype=np.int16)
                for c in self.voice.synthesize(text)
            ]
            raw_audio = np.concatenate(audio_chunks)
            input_file = "temp_in.wav"
            wav.write(input_file, 22050, raw_audio)

            # 2. Chuyển giọng RVC (nếu có); fallback về Piper nếu lỗi
            output_file = self._rvc_output(input_file)

            if output_file is not None and os.path.exists(output_file):
                sr, rvc_audio = wav.read(output_file)
                final_audio = rvc_audio.astype(np.float32) / 32768.0
                print("🔊 Kafka đang nói...")
                sd.play(final_audio, samplerate=sr,
                        device=config.AUDIO_DEVICE if config.AUDIO_DEVICE >= 0 else None)
                sd.wait()
                print("✅ Hoàn tất.")
            else:
                # Fallback: phát trực tiếp giọng Piper gốc
                self._speak_piper(text)
        except Exception as e:
            print(f"❌ Lỗi thực thi: {e}")
            # Cố phát giọng Piper gốc như phương án cuối
            try:
                self._speak_piper(text)
            except Exception:
                pass


if __name__ == "__main__":
    kafka = KafkaTTS()
    kafka.speak("Chào cậu, tôi là Linh. Rất vui vì cuối cùng hệ thống cũng đã thông suốt.")
