"""Bonus: compare a displayed clock with the clock seen by the camera."""

import argparse
from time import perf_counter_ns

import cv2
import numpy as np

from .CameraSubsystem import CameraConfiguration, CameraSubsystem
from .Preview import QUIT_KEYS, preview_key


BACKENDS = {"auto": cv2.CAP_ANY, "dshow": cv2.CAP_DSHOW, "msmf": cv2.CAP_MSMF}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", choices=BACKENDS, default="dshow")
    parser.add_argument("--size", nargs=2, metavar=("WIDTH", "HEIGHT"), type=int, default=(1280, 720))
    args = parser.parse_args()
    width, height = args.size
    config = CameraConfiguration(backend=BACKENDS[args.backend], width=width, height=height, target_fps=30)

    window = "Camera latency experiment"
    clock_start = perf_counter_ns()
    paused = False
    panel = np.zeros((450, 1040, 3), dtype=np.uint8)

    try:
        with CameraSubsystem(config) as camera:
            print(f"Backend reports: {camera.get_settings()}")
            print("Aim the camera at the left clock. Press Space to freeze both values.")
            while True:
                if not paused:
                    frame = camera.read()

                    # Put the current elapsed millisecond clock on the left.
                    # The older value must be read from the camera image on
                    # the right, where the monitor itself appears in the frame.
                    panel.fill(0)
                    elapsed_ms = (perf_counter_ns() - clock_start) // 1_000_000
                    cv2.putText(panel, f"{elapsed_ms:08d} ms", (23, 205), cv2.FONT_HERSHEY_SIMPLEX,
                                1.35, (255, 255, 255), 3, cv2.LINE_AA)
                    cv2.putText(panel, "Space: freeze / resume", (23, 269), cv2.FONT_HERSHEY_SIMPLEX,
                                .72, (255, 255, 255), 1, cv2.LINE_AA)

                    # Fit the preview without stretching it. Resize is used
                    # only to present the experiment, outside the capture API.
                    source_height, source_width = frame.image.shape[:2]
                    scale = min(620 / source_width, 440 / source_height)
                    resized = cv2.resize(frame.image, (max(1, round(source_width * scale)),
                                                      max(1, round(source_height * scale))))
                    display_height, display_width = resized.shape[:2]
                    panel[5:5 + display_height, 410:410 + display_width] = resized

                # Freeze this exact image and both timestamps together. The
                # difference is an approximate camera-to-preview delay. Clock
                # updates, screen refresh, and exposure limit its precision.
                cv2.imshow(window, panel)
                key = preview_key(window)
                if key in QUIT_KEYS:
                    break
                if key == ord(" "):
                    paused = not paused
                    if paused:
                        print(f"Current clock: {elapsed_ms} ms. Subtract the older value visible in the camera image.")
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
