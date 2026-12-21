import threading
import time
from collections import deque
from dataclasses import dataclass, field

@dataclass
class Card:
    number: int
    text: str
    status: str = "waiting"   # waiting | drawing | done
    created: float = field(default_factory=time.time)

class CardQueue:
    """카드 문구와 번호만 보관 (학생의 원문 발화는 저장하지 않음)"""
    def __init__(self):
        self._lock = threading.Lock()
        self._next = 1
        self._waiting = deque()
        self.current = None
        self.done = deque(maxlen=30)

    def add(self, text: str) -> int:
        with self._lock:
            c = Card(self._next, text)
            self._next += 1
            self._waiting.append(c)
            return c.number

    def pop_next(self):
        with self._lock:
            if not self._waiting:
                return None
            self.current = self._waiting.popleft()
            self.current.status = "drawing"
            return self.current

    def finish_current(self):
        with self._lock:
            if self.current:
                self.current.status = "done"
                self.done.append(self.current)
                self.current = None

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "waiting": [c.number for c in self._waiting],
                "drawing": self.current.number if self.current else None,
                "current_text": self.current.text if self.current else None,
                "done": [c.number for c in list(self.done)[-5:]],
                "waiting_count": len(self._waiting),
            }

    def waiting_count(self) -> int:
        with self._lock:
            return len(self._waiting)
