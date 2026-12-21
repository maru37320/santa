import threading
import numpy as np
import sounddevice as sd
import soundfile as sf
from pynput import keyboard
import config

# ---------- 푸시투토크 ----------
_pressed = threading.Event()
_key_name = config.PTT_KEY

def _match(key) -> bool:
    try:
        return key.char == _key_name
    except AttributeError:
        return getattr(key, "name", None) == _key_name

def _on_press(key):
    if _match(key):
        _pressed.set()

def _on_release(key):
    if _match(key):
        _pressed.clear()

keyboard.Listener(on_press=_on_press, on_release=_on_release, daemon=True).start()

def wait_press():
    _pressed.wait()

def record(path: str = "input.wav") -> str | None:
    frames = []
    def cb(indata, n, t, s):
        frames.append(indata.copy())
    elapsed = 0.0
    with sd.InputStream(samplerate=config.SAMPLE_RATE, channels=1, callback=cb):
        while _pressed.is_set() and elapsed < config.MAX_RECORD_SEC:
            sd.sleep(50)
            elapsed += 0.05
    if not frames:
        return None
    data = np.concatenate(frames)
    if len(data) < config.SAMPLE_RATE * config.MIN_RECORD_SEC:
        return None
    sf.write(path, data, config.SAMPLE_RATE)
    return path

# ---------- LED (ESP32 시리얼, 선택) ----------
_ser = None
if config.LED_PORT:
    try:
        import serial
        _ser = serial.Serial(config.LED_PORT, 115200, timeout=0)
    except Exception as e:
        print("LED 포트 열기 실패:", e)

def led(level: float):
    """level 0.0~1.0 -> ESP32로 '0~255\\n' 전송"""
    if _ser:
        try:
            _ser.write(f"{int(max(0, min(1, level)) * 255)}\n".encode())
        except Exception:
            pass

# ---------- 재생 (재생 중 볼륨에 맞춰 LED) ----------
def play(path: str):
    data, sr = sf.read(path, dtype="float32")
    if data.ndim > 1:
        mono = data.mean(axis=1)
    else:
        mono = data
    sd.play(data, sr)
    win = int(sr * 0.05)
    for i in range(0, len(mono), win):
        chunk = mono[i:i + win]
        if len(chunk):
            led(min(1.0, float(np.sqrt(np.mean(chunk ** 2))) * 6))
        sd.sleep(50)
    sd.wait()
    led(0)
