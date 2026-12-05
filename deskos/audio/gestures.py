"""Pure gesture timing and mode dispatch logic."""
from dataclasses import dataclass
from typing import Callable

@dataclass
class GestureRecognizer:
    tap_gap: float = .55
    quick_double_gap: float = .28
    taps: list[float] | None = None
    def __post_init__(self):
        self.taps = []
    def add_tap(self, timestamp: float) -> None:
        self.taps.append(timestamp)
    def pop_gesture(self, now: float) -> tuple[int, bool] | None:
        if not self.taps or now - self.taps[-1] <= self.tap_gap:
            return None
        taps, self.taps = self.taps, []
        quick = len(taps) == 2 and taps[-1] - taps[0] <= self.quick_double_gap
        return len(taps), quick

class GestureDispatcher:
    def __init__(self, mode: str, mode_order: tuple[str, ...], action: Callable[[str, int], None]):
        self.mode, self.mode_order, self.action = mode, mode_order, action
    def dispatch(self, count: int, quick: bool = False) -> bool:
        if quick and count == 2:
            self.mode = self.mode_order[(self.mode_order.index(self.mode) + 1) % len(self.mode_order)]
            return False
        if count == 5:
            return True
        self.action(self.mode, count)
        return False
