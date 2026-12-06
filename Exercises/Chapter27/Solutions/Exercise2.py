"""Exercise 27.2: inspect native bounds with explicit edge semantics."""

from dataclasses import dataclass
import ctypes
from ctypes import wintypes

from Exercises.Chapter25.Solutions.Exercise1 import bind
from .Exercise1 import visible_owned


@dataclass(frozen=True)
class Bounds:
    left: int
    top: int
    right: int
    bottom: int

    @property
    def size(self) -> tuple[int, int]:
        return self.right - self.left, self.bottom - self.top

    def contains(self, point: tuple[int, int]) -> bool:
        # Windows RECT includes its left/top edge and omits right/bottom.
        x, y = point
        return self.left <= x < self.right and self.top <= y < self.bottom


def window_bounds(handle: int) -> Bounds:
    user = ctypes.WinDLL("user32", use_last_error=True)
    query = bind(user, "GetWindowRect", (wintypes.HWND, ctypes.POINTER(wintypes.RECT)), wintypes.BOOL)
    native = wintypes.RECT()
    if not query(handle, ctypes.byref(native)):
        raise ctypes.WinError(ctypes.get_last_error())
    return Bounds(native.left, native.top, native.right, native.bottom)


def main() -> None:
    fixture = Bounds(-800, 70, -160, 510)
    assert fixture.size == (640, 440) and fixture.contains((-800, 70)) and not fixture.contains((-160, 70))
    print(f"Synthetic screen rectangle {fixture}; size {fixture.size}")
    for handle in visible_owned():
        print(f"Owned window bounds: {window_bounds(handle)}")


if __name__ == "__main__":
    main()
