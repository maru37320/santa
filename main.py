import threading
import time
import traceback
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

import config
import safety
import fallback
import ai
from queue_store import CardQueue

if config.HW_MODE == "real":
    import hardware as hw
else:
    import hardware_mock as hw

cards = CardQueue()
state = {"status": "IDLE", "heard": "", "reply": "", "ticket": None}
BUSY_THRESHOLD = 8   # 대기 카드가 이만큼 넘으면 산타가 밀림 안내

def set_state(**kw):
    state.update(kw)

def play_fallback(key: str):
    p = fallback.audio_path(key)
    if p:
        hw.play(p)
    else:
        print(f"[폴백 음성 없음: {key}] {fallback.LINES.get(key)}")

def handle_one_turn():
    """버튼 1회 = 대화 1턴 처리"""
    set_state(status="LISTENING", heard="", reply="", ticket=None)
    wav = hw.record()
    if not wav:
        set_state(status="IDLE")
        return

    set_state(status="THINKING")
    try:
        text = wav[5:] if wav.startswith("TEXT:") else ai.stt(wav)
    except Exception:
        traceback.print_exc()
        set_state(status="SPEAKING")
        play_fallback("net_error")
        return

    if not text:
        set_state(status="SPEAKING")
        play_fallback("retry")
        return
    set_state(heard=text)

    serious_kw = safety.is_serious(text)
    try:
        result = ai.think(text)
    except Exception:
        traceback.print_exc()
        set_state(status="SPEAKING")
        play_fallback("serious" if serious_kw else "net_error")
        card = fallback.random_card_text()
        set_state(ticket=cards.add(card))
        return

    flagged = serious_kw or result["safety_flag"]
    reply = result["reply"]
    card_text = safety.clean_card_text(result["card_text"], config.CARD_MAX_CHARS)

    # 카드 문구 안전 검증: 민감/부적절하면 범용 문구로 교체
    if flagged or not safety.is_card_safe(card_text):
        card_text = fallback.random_card_text()
    if safety.has_bad_words(reply) or not reply:
        reply = fallback.LINES["retry"]

    # 밀림 안내
    if cards.waiting_count() >= BUSY_THRESHOLD:
        reply += " 그리고 지금 카드가 많이 밀려 있어서 조금 기다려야 해요."

    set_state(status="SPEAKING", reply=reply)
    try:
        hw.play(ai.tts(reply))
    except Exception:
        traceback.print_exc()
        play_fallback("serious" if flagged else "net_error")

    ticket = cards.add(card_text)
    set_state(ticket=ticket)
    print(f"[카드 #{ticket}] {card_text}")   # 학생 원문은 로그에 남기지 않음

def conversation_loop():
    last_activity = time.time()
    idle_keys = ["idle1", "idle2"]
    idx = 0
    while True:
        try:
            hw.wait_press()
            last_activity = time.time()
            handle_one_turn()
        except Exception:
            traceback.print_exc()
        finally:
            set_state(status="IDLE")

def plotter_loop():
    """플로터 모델 확정 후 여기에 연결. 지금은 가짜로 5초 대기."""
    import plotter
    while True:
        card = cards.pop_next()
        if not card:
            time.sleep(0.5)
            continue
        try:
            plotter.draw_card(card.number, card.text)
        except Exception:
            traceback.print_exc()
        finally:
            cards.finish_current()

@asynccontextmanager
async def lifespan(app: FastAPI):
    threading.Thread(target=conversation_loop, daemon=True).start()
    threading.Thread(target=plotter_loop, daemon=True).start()
    yield

app = FastAPI(lifespan=lifespan)

@app.get("/state")
def get_state():
    return {**state, "queue": cards.snapshot()}

app.mount("/", StaticFiles(directory="static", html=True), name="static")
