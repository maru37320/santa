import threading
import time
import traceback
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import config
import safety
import fallback
import ai
import plotter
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


def make_card_text(raw_card: str, flagged: bool) -> str:
    card = safety.clean_card_text(raw_card, config.CARD_MAX_CHARS)
    if flagged or not safety.is_card_safe(card):
        card = fallback.random_card_text()
    return card


def handle_one_turn():
    """버튼 1회 = 대화 1턴 처리 (real 모드)"""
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
        set_state(ticket=cards.add(fallback.random_card_text()))
        return

    flagged = serious_kw or result["safety_flag"]
    reply = result["reply"]
    card_text = make_card_text(result["card_text"], flagged)

    if safety.has_bad_words(reply) or not reply:
        reply = fallback.LINES["retry"]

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
    while True:
        try:
            hw.wait_press()
            handle_one_turn()
        except Exception:
            traceback.print_exc()
        finally:
            set_state(status="IDLE")


def plotter_loop():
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
    if config.HW_MODE == "real":
        threading.Thread(target=conversation_loop, daemon=True).start()
    threading.Thread(target=plotter_loop, daemon=True).start()
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/state")
def get_state():
    return {**state, "queue": cards.snapshot()}


class Say(BaseModel):
    text: str


@app.post("/debug/say")
def debug_say(s: Say):
    """테스트용: 음성 대신 텍스트로 대화 1턴 실행"""
    def run():
        set_state(status="THINKING", heard=s.text, reply="")
        try:
            r = ai.think(s.text)
        except Exception:
            traceback.print_exc()
            set_state(status="IDLE")
            return
        flagged = safety.is_serious(s.text) or r["safety_flag"]
        card = make_card_text(r["card_text"], flagged)
        set_state(status="IDLE", reply=r["reply"], ticket=cards.add(card))
    threading.Thread(target=run, daemon=True).start()
    return {"ok": True}


@app.post("/operator/done")
def operator_done():
    plotter.operator_done.set()
    return {"ok": True}


app.mount("/", StaticFiles(directory="static", html=True), name="static")
