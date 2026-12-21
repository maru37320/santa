import os, time, threading
import config, cardtext

operator_done = threading.Event()   # manual 모드: 운영자가 '완료' 누르면 set
os.makedirs("out", exist_ok=True)

def draw_card(number: int, text: str):
    paths, w, h = cardtext.text_to_paths(text)
    svg = f"out/card_{number}.svg"
    cardtext.to_svg(paths, w, h, svg)

    if config.PLOTTER_MODE == "mock":
        print(f"[플로터 모의] #{number}: {text} (획 {len(paths)}개)")
        time.sleep(5)

    elif config.PLOTTER_MODE == "manual":
        print(f"[수동 출력 대기] #{number}: {text}")
        operator_done.clear()
        operator_done.wait(timeout=600)      # 운영 화면에서 '완료'

    elif config.PLOTTER_MODE == "gcode":
        import serial
        lines = cardtext.to_gcode(paths, config.ORIGIN_X, config.ORIGIN_Y)
        with serial.Serial(config.PLOTTER_PORT, config.PLOTTER_BAUD, timeout=5) as s:
            s.write(b"\r\n\r\n"); time.sleep(2); s.reset_input_buffer()
            for ln in lines:
                s.write((ln + "\n").encode())
                while True:                  # 'ok' 올 때까지 대기
                    r = s.readline().decode(errors="ignore").strip()
                    if r.startswith("ok"): break
                    if r.startswith("error"):
                        raise RuntimeError(f"{ln} -> {r}")
