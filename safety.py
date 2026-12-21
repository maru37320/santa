import re

# 심각한 내용 키워드 (1차 필터. LLM의 safety_flag와 함께 사용)
SERIOUS = ["자살", "죽고싶", "죽고 싶", "자해", "死", "때려", "맞았", "왕따", "학폭", "학대", "극단"]
# 반복하면 안 되는 표현
BAD_WORDS = ["씨발", "시발", "병신", "개새", "좆", "지랄", "꺼져"]

def is_serious(text: str) -> bool:
    t = text.replace(" ", "")
    return any(k.replace(" ", "") in t for k in SERIOUS)

def has_bad_words(text: str) -> bool:
    t = text.replace(" ", "")
    return any(b in t for b in BAD_WORDS)

def clean_card_text(text: str, max_chars: int) -> str:
    """카드에 쓸 문구 정리: 개행/특수문자 제거, 길이 제한"""
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"[^\w\s,.!?~가-힣]", "", text)
    if len(text) > max_chars:
        text = text[:max_chars].rstrip()
    return text

def is_card_safe(text: str) -> bool:
    return bool(text) and not has_bad_words(text) and not is_serious(text)
