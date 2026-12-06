"""Rolling loop statistics, independent of OpenCV and the preview."""

from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class PerformanceStatistics:
    samples: int
    instantaneous_fps: float
    average_fps: float
    minimum_ms: float
    maximum_ms: float
    mean_ms: float


class PerformanceMonitor:
    def __init__(self, history_size: int = 120) -> None:
        if history_size <= 0:
            raise ValueError("History size must be positive.")

        # Bounded by sample count. Appending a new duration automatically
        # discards the oldest one after the window fills.
        self._history: deque[int] = deque(maxlen=history_size)

    def record(self, duration_ns: int) -> None:
        # Only record completed intervals. A zero-duration sample would cause
        # division by zero and has no meaningful instantaneous frame rate.
        if duration_ns <= 0:
            raise ValueError("The duration of a completed loop must be positive.")
        self._history.append(duration_ns)

    def get_statistics(self) -> PerformanceStatistics | None:
        if not self._history:
            return None

        samples = len(self._history)
        total_ns = sum(self._history)

        # Throughput counts frames over total elapsed time. The arithmetic
        # mean of the per-frame FPS figures would overemphasize short frames.
        # Convert ns to ms only for the statistics that will be displayed.
        return PerformanceStatistics(
            samples=samples,
            instantaneous_fps=1_000_000_000 / self._history[-1],
            average_fps=samples * 1_000_000_000 / total_ns,
            minimum_ms=min(self._history) / 1_000_000,
            maximum_ms=max(self._history) / 1_000_000,
            mean_ms=total_ns / samples / 1_000_000,
        )

    def reset(self) -> None:
        # Reset when a benchmark condition changes so one rollup represents
        # a single workload, rather than a blend of different delays.
        self._history.clear()
