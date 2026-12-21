import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
HW_MODE = os.getenv("HW_MODE", "mock")      # mock | real
LED_PORT = os.getenv("LED_PORT", "")        # 예: COM5, /dev/ttyUSB0 (비우면 LED 미사용)

# 모델명은 바뀔 수 있으니 OpenAI 문서에서 확인하세요
STT_MODEL = "whisper-1"
LLM_MODEL = "gpt-4o-mini"
TTS_MODEL = "gpt-4o-mini-tts"
TTS_VOICE = "onyx"
TTS_STYLE = "따뜻하고 인자한 할아버지 산타 목소리로, 천천히 말해줘."

SAMPLE_RATE = 16000
MAX_RECORD_SEC = 15
MIN_RECORD_SEC = 0.5
PTT_KEY = "space"              # 푸시투토크 키 (USB 버튼을 키보드로 인식시키면 이 키로 설정)

CARD_MAX_CHARS = 30
API_TIMEOUT_SEC = 20
