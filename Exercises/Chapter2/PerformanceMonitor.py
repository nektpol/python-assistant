from collections import deque
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class PerformanceStatistics:
    """
    Represents a snapshot of the current performance measurements.

    All frame durations are expressed in milliseconds.
    """

    sample_count: int

    instantaneous_fps: float
    average_fps: float

    minimum_frame_time: float
    maximum_frame_time: float
    average_frame_time: float


class PerformanceMonitor:
    """
    Maintains a bounded history of execution durations.

    This class can measure camera loops, image processing,
    gesture recognition or any other repetitive operation.
    """

    def __init__(self, history_size: int = 120):

        if history_size <= 0:
            raise ValueError("History size must be positive.")

        # When the deque reaches its maximum length, adding a new
        # measurement automatically removes the oldest measurement.
        self._frame_times = deque(maxlen=history_size)

    def record(self, duration_ns: int) -> None:
        """
        Records the duration of a completed iteration.

        The input is expressed in nanoseconds.
        """

        if duration_ns <= 0:
            raise ValueError("Duration must be positive.")

        self._frame_times.append(duration_ns)

    def get_statistics(self) -> Optional[PerformanceStatistics]:
        """
        Calculates performance statistics from the rolling history.

        Returns None if there are no available measurements yet.
        """

        sample_count = len(self._frame_times)

        if sample_count == 0:
            return None

        total_duration = sum(self._frame_times)

        average_duration = total_duration / sample_count

        latest_duration = self._frame_times[-1]

        # There are 1,000,000,000 nanoseconds in one second.
        instantaneous_fps = 1_000_000_000 / latest_duration

        # Throughput = completed iterations / elapsed seconds.
        average_fps = (
            sample_count * 1_000_000_000 / total_duration
        )

        # Convert nanoseconds to milliseconds for display.
        minimum_ms = min(self._frame_times) / 1_000_000

        maximum_ms = max(self._frame_times) / 1_000_000

        average_ms = average_duration / 1_000_000

        return PerformanceStatistics(
            sample_count=sample_count,

            instantaneous_fps=instantaneous_fps,
            average_fps=average_fps,

            minimum_frame_time=minimum_ms,
            maximum_frame_time=maximum_ms,
            average_frame_time=average_ms
        )

    def reset(self) -> None:
        """Clears all recorded performance measurements."""

        self._frame_times.clear()