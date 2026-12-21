import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
HW_MODE = os.getenv("HW_MODE", "mock")          # mock | real
LED_PORT = os.getenv("LED_PORT", "")            # 예: COM5 (비우면 LED 미사용)

# 모델명은 바뀔 수 있으니 OpenAI 문서에서 확인하세요
STT_MODEL = "whisper-1"
LLM_MODEL = "gpt-4o-mini"
TTS_MODEL = "gpt-4o-mini-tts"
TTS_VOICE = "onyx"
TTS_STYLE = "따뜻하고 인자한 할아버지 산타 목소리로, 천천히 말해줘."

SAMPLE_RATE = 16000
MAX_RECORD_SEC = 15
MIN_RECORD_SEC = 0.5
PTT_KEY = "space"               # 푸시투토크 키

CARD_MAX_CHARS = 30
API_TIMEOUT_SEC = 20

# ---------- 플로터 ----------
PLOTTER_MODE = os.getenv("PLOTTER_MODE", "mock")   # mock | manual | gcode
PLOTTER_PORT = os.getenv("PLOTTER_PORT", "COM3")
PLOTTER_BAUD = int(os.getenv("PLOTTER_BAUD", "115200"))

# 폰트 (Windows 예: C:/Windows/Fonts/NanumGothic.ttf, 나눔고딕 설치 필요)
FONT_PATH = os.getenv("FONT_PATH", "/usr/share/fonts/truetype/nanum/NanumGothic.ttf")

# 카드 크기 확정되면 수정
TEXT_AREA_W_MM = 80
TEXT_AREA_H_MM = 40
ORIGIN_X = 10
ORIGIN_Y = 10
