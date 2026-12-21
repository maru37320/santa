"""폴백 대사를 wav로 미리 생성 (인터넷 되는 환경에서 1회 실행 후 git에 커밋)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import ai, fallback

os.makedirs(fallback.FALLBACK_DIR, exist_ok=True)
for key, line in fallback.LINES.items():
    out = os.path.join(fallback.FALLBACK_DIR, f"{key}.wav")
    ai.tts(line, out)
    print("생성:", out)
