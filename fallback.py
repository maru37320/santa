import os
import random

FALLBACK_DIR = "fallback_audio"

# key: 파일명, value: 대사 (tools/make_fallback_audio.py 가 wav로 만들어 줌)
LINES = {
    "retry": "미안해요, 잘 못 들었어요. 한 번만 다시 말해줄래요?",
    "net_error": "산타의 썰매가 잠깐 눈길에 멈췄어요. 잠시 후 다시 이야기해 줄래요?",
    "serious": "그 이야기는 혼자 간직하기엔 무거울 수 있어요. 믿을 수 있는 선생님이나 상담실에 꼭 이야기해 보세요. 산타도 응원할게요.",
    "busy": "지금 카드가 많이 밀려 있어요. 조금만 기다려 주세요.",
    "idle1": "호호호, 포춘쿠키는 받았나요? 이쪽으로 와서 이야기해 봐요.",
    "idle2": "메리 크리스마스! 산타에게 하고 싶은 말이 있나요?",
}

# AI 실패 시 쓰는 범용 카드 문구
CARD_FALLBACKS = [
    "오늘도 충분히 잘하고 있어",
    "네 노력은 이미 빛나고 있어",
    "작은 걸음도 큰 길이 돼",
    "넌 생각보다 훨씬 멋져",
    "좋은 일이 곧 찾아올 거야",
    "천천히 가도 괜찮아",
    "너의 내일을 응원해",
    "행복한 연말 보내렴",
    "걱정은 눈처럼 녹을 거야",
    "올해도 수고 많았어",
]

def random_card_text() -> str:
    return random.choice(CARD_FALLBACKS)

def audio_path(key: str):
    p = os.path.join(FALLBACK_DIR, f"{key}.wav")
    return p if os.path.exists(p) else None
