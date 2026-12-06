"""Exercise 20.2: model result age under two pending-frame policies."""

from collections import deque


def simulate(latest_only: bool) -> tuple[list[int], int, int]:
    pending = deque()
    ages = []
    replaced = 0
    for tick in range(12):
        # The producer runs every tick. Consumption happens every third tick.
        # Each queued number is the original receipt time of that frame.
        if latest_only and pending:
            replaced += len(pending)
            pending.clear()
        pending.append(tick)
        if tick % 3 == 2:
            ages.append(tick - pending.popleft())
    return ages, replaced, len(pending)


def main() -> None:
    fifo, latest = simulate(False), simulate(True)
    assert fifo == ([2, 4, 6, 8], 0, 8)
    assert latest == ([0, 0, 0, 0], 8, 0)
    print(f"FIFO ages, replaced, pending: {fifo}; latest-frame result: {latest}")


if __name__ == "__main__":
    main()
