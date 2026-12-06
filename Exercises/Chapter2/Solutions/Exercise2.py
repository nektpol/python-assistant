"""Exercise 2.2: compare requested, reported, and delivered camera settings."""

from datetime import datetime
from pathlib import Path

import cv2

from .Preview import QUIT_KEYS, preview_key


RESOLUTIONS = ((640, 480), (1280, 720), (1920, 1080))
FRAME_RATES = (30, 60)
SNAPSHOT_DIR = Path(__file__).resolve().parents[2] / "Exports" / "Solutions" / "Chapter2"


def request_mode(capture: cv2.VideoCapture, width: int, height: int, fps: int) -> list[bool]:
    # Apply every property even if a previous setter failed. A false result
    # or exception reports that setter's behavior and leaves the other modes
    # available for inspection.
    accepted = []
    for property_id, value in ((cv2.CAP_PROP_FRAME_WIDTH, width),
                               (cv2.CAP_PROP_FRAME_HEIGHT, height),
                               (cv2.CAP_PROP_FPS, fps)):
        try:
            accepted.append(capture.set(property_id, value))
        except cv2.error as error:
            print(f"  Property {property_id} raised: {error}")
            accepted.append(False)
    return accepted


def reported_mode(capture: cv2.VideoCapture) -> tuple[int, int, float]:
    # Getters describe the backend's state. In particular, CAP_PROP_FPS is
    # a reported value. Exercise 2.4 measures actual frames per second.
    return (int(capture.get(cv2.CAP_PROP_FRAME_WIDTH)),
            int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT)), capture.get(cv2.CAP_PROP_FPS))


def main() -> None:
    capture = cv2.VideoCapture()
    window = "Camera configuration - S saves, Q exits"
    try:
        if not capture.open(0, cv2.CAP_ANY) or not capture.isOpened():
            raise RuntimeError("Could not open camera index 0.")

        print(f"Active backend: {capture.getBackendName()}")
        print("Default reported mode (width, height, FPS):", reported_mode(capture))

        # This quick exercise applies requests to the same open device. The
        # benchmark later reopens for each case to control what carries over.
        for width, height in RESOLUTIONS:
            for fps in FRAME_RATES:
                accepted = request_mode(capture, width, height, fps)
                reported_width, reported_height, reported_fps = reported_mode(capture)

                # Inspect a delivered frame to learn its actual dimensions.
                # Check both equalities so a negotiated fallback is visible
                # even when the frame agrees with the backend's report.
                ok, frame = capture.read()
                observed = (frame.shape[1], frame.shape[0]) if ok and frame is not None and frame.size else None
                print(f"Requested {width}x{height} @ {fps} | setters={accepted} | "
                      f"reported {reported_width}x{reported_height} @ {reported_fps:.2f} | "
                      f"observed {observed} | matches request={observed == (width, height)} | "
                      f"matches report={observed == (reported_width, reported_height)}")

        request_mode(capture, 1280, 720, 30)
        while True:
            ok, frame = capture.read()
            if not ok or frame is None or frame.size == 0:
                raise RuntimeError("No valid frame for the preview.")
            cv2.imshow(window, frame)
            key = preview_key(window)
            if key in QUIT_KEYS:
                break

            if key in (ord("s"), ord("S")):
                # Only create an export directory when asked to take a
                # snapshot. The timestamp also distinguishes rapid captures.
                SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
                name = datetime.now().strftime("snapshot_%Y%m%d_%H%M%S_%f.png")
                path = SNAPSHOT_DIR / name
                if not cv2.imwrite(str(path), frame):
                    raise OSError(f"Could not write {path}")
                print(f"Saved {path}")
    finally:
        capture.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
