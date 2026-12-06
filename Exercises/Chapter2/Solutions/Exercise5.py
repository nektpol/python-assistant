"""Exercise 2.5: run a preview using a camera owner and a separate profiler."""

import logging
from time import perf_counter_ns

import cv2

from .CameraSubsystem import CameraConfiguration, CameraError, CameraSubsystem
from .PerformanceMonitor import PerformanceMonitor
from .Preview import QUIT_KEYS, draw_lines, preview_key


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    # These are requests. Change the index or backend here for another camera.
    # The window below is sized independently from the negotiated frame mode.
    configuration = CameraConfiguration(camera_index=0, backend=cv2.CAP_DSHOW,
                                        width=1280, height=720, target_fps=60)
    monitor = PerformanceMonitor()
    window = "JARVIS reference preview"

    try:
        # The context manager opens the device on entry and releases it on
        # all exits, including an exception in any application-side code.
        with CameraSubsystem(configuration) as camera:
            print(f"Requested: {configuration}")
            print(f"Backend reports: {camera.get_settings()}")
            cv2.namedWindow(window, cv2.WINDOW_NORMAL)
            cv2.resizeWindow(window, 960, 540)

            while True:
                start = perf_counter_ns()
                frame = camera.read()
                if frame.frame_index == 0:
                    height, width = frame.image.shape[:2]
                    print(f"First delivered frame: {width} x {height}")

                # The camera owner returns image data and the receipt clock.
                # The application chooses how to use them and owns all GUI
                # calls. The timestamp is local and meaningful as a duration.
                stats = monitor.get_statistics()
                lines = [f"Frame {frame.frame_index}", f"Received {frame.timestamp_ns} ns on the application clock"]
                if stats is not None:
                    lines.append(f"Loop {stats.mean_ms:.2f} ms | Rolling throughput {stats.average_fps:.2f} FPS")
                lines.append("Q or Escape: exit")
                draw_lines(frame.image, lines)

                cv2.imshow(window, frame.image)
                key = preview_key(window)

                # Record only once display/events has returned. This iteration
                # will contribute to the overlay on the next frame.
                monitor.record(perf_counter_ns() - start)
                if key in QUIT_KEYS:
                    return 0
    except (CameraError, cv2.error) as error:
        logging.error("Preview failed: %s", error)
        return 1
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    raise SystemExit(main())
