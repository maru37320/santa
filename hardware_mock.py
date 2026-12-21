"""장비 없이 테스트. 버튼 대신 엔터, 녹음 대신 텍스트 입력."""

def wait_press():
    input("\n[엔터를 누르면 '버튼 누름'으로 간주]")

def record() -> str | None:
    text = input("학생이 한 말을 입력하세요 (빈 줄=녹음 실패): ").strip()
    return ("TEXT:" + text) if text else None

def play(path: str):
    print(f"[재생] {path}")

def led(level: float):
    pass
