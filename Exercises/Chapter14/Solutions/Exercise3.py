"""Exercise 14.3: replay the same swipe across different sample rates."""

from .Exercise1 import Sample
from .Exercise2 import swipe


def path_at(fps: int) -> list[Sample]:
    # Define a physical trajectory as a function of seconds, then sample it.
    return [Sample(i / fps, (.25 + .8 * i / fps, .55)) for i in range(round(.5 * fps) + 1)]


def main() -> None:
    for rate in (30, 90):
        assert swipe(path_at(rate)) == "Right"
        print(f"{rate} FPS: Right")
    reversing = [Sample(i * .05, (x, .55)) for i, x in enumerate([.2, .4, .65, .5, .3, .45, .55])]
    assert swipe(reversing) is None
    interrupted = path_at(30)
    interrupted[5] = Sample(interrupted[5].seconds, None)
    assert swipe(interrupted) is None
    print("A reversal and an interrupted path are rejected.")


if __name__ == "__main__":
    main()
