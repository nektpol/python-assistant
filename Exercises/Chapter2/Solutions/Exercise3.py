"""Exercise 2.3: measure a loop, display completed samples, and vary load."""

from dataclasses import dataclass
from time import perf_counter_ns, sleep

import cv2

from .CameraSubsystem import CameraConfiguration, CameraSubsystem
from .PerformanceMonitor import PerformanceMonitor
from .Preview import QUIT_KEYS, draw_lines, preview_key


DELAY_KEYS = {ord("0"): 0, ord("1"): 10, ord("2"): 30, ord("3"): 60}


@dataclass(frozen=True)
class CompletedLoop:
    # Keep one unit for all intervals while measuring. The overlay converts
    # nanoseconds to milliseconds, and the monitor converts ns to FPS.
    acquisition_ns: int
    processing_ns: int
    display_ns: int


def main() -> None:
    configuration = CameraConfiguration(backend=cv2.CAP_ANY, target_fps=30)
    window = "Camera performance monitor"
    monitor = PerformanceMonitor(history_size=120)
    previous: CompletedLoop | None = None
    delay_ms = 0

    try:
        with CameraSubsystem(configuration) as camera:
            print(f"Reported settings: {camera.get_settings()}")
            while True:
                # Boundaries are shared between adjacent stages. Subtracting
                # them measures each stage once and also yields a loop total.
                loop_start = perf_counter_ns()
                frame = camera.read()
                read_end = perf_counter_ns()

                # sleep adds waiting time rather than doing CPU work. This
                # controlled load makes it easy to compare 0, 10, 30 and 60 ms.
                if delay_ms:
                    sleep(delay_ms / 1000)
                statistics = monitor.get_statistics()

                # The current display step has yet to happen. Use only a
                # completed iteration together with its correct delay setting.
                lines = [f"Artificial processing delay: {delay_ms} ms"]
                if statistics is not None and previous is not None:
                    last_loop_ns = previous.acquisition_ns + previous.processing_ns + previous.display_ns
                    lines.extend([
                        f"Instant FPS {statistics.instantaneous_fps:.2f} | Window FPS {statistics.average_fps:.2f}",
                        f"Previous full loop {last_loop_ns / 1e6:.2f} ms",
                        f"Min/mean/max {statistics.minimum_ms:.2f} / {statistics.mean_ms:.2f} / {statistics.maximum_ms:.2f} ms",
                        f"Previous read {previous.acquisition_ns / 1e6:.2f} ms",
                        f"Previous processing + overlay {previous.processing_ns / 1e6:.2f} ms",
                        f"Previous display/events {previous.display_ns / 1e6:.2f} ms",
                        f"History: {statistics.samples} completed iterations",
                    ])
                else:
                    lines.append("Waiting for the first complete sample at this delay")
                lines.append("0/1/2/3: choose delay | Q or Escape: exit")
                draw_lines(frame.image, lines)
                processing_end = perf_counter_ns()

                # This time includes submitting the image and pumping GUI
                # events. Actual monitor scanout can happen later.
                cv2.imshow(window, frame.image)
                key = preview_key(window)
                loop_end = perf_counter_ns()

                previous = CompletedLoop(read_end - loop_start, processing_end - read_end, loop_end - processing_end)
                monitor.record(loop_end - loop_start)

                next_delay = DELAY_KEYS.get(key, delay_ms)
                if key in QUIT_KEYS or next_delay != delay_ms:
                    # Print a summary at changes and exit so timing output
                    # does not add a console write to every measured frame.
                    statistics = monitor.get_statistics()
                    if statistics is not None:
                        print(f"{delay_ms} ms delay: {statistics.samples} samples, "
                              f"{statistics.mean_ms:.2f} ms mean loop, {statistics.average_fps:.2f} FPS")
                    if key in QUIT_KEYS:
                        break
                    delay_ms = next_delay
                    previous = None
                    monitor.reset()
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
