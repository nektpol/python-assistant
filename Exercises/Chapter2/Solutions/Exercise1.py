"""Exercise 2.1: open a camera, show frames, and verify a clean reopen."""

import cv2

from .Preview import QUIT_KEYS, preview_key


def run_camera_feed(camera_index: int = 0) -> None:
    window = "Live camera feed - Q or Escape to exit"
    capture = cv2.VideoCapture()
    try:
        # Sending open inside the try keeps setup and the frame loop in one
        # cleanup scope. CAP_ANY asks OpenCV to choose a capture backend.
        if not capture.open(camera_index, cv2.CAP_ANY) or not capture.isOpened():
            raise RuntimeError(f"Could not open camera index {camera_index}.")
        print(f"Backend: {capture.getBackendName()}")
        print(f"Reported FPS: {capture.get(cv2.CAP_PROP_FPS):.2f}")

        reported_frame = False
        while True:
            # Validate the frame before accessing shape or passing the image to
            # HighGUI. A failed read can return False, None, or an empty array.
            success, frame = capture.read()
            if not success or frame is None or frame.size == 0:
                raise RuntimeError("The camera stopped delivering usable frames.")
            if not reported_frame:
                height, width = frame.shape[:2]
                print(f"First delivered frame: {width} x {height}, {frame.dtype}")
                reported_frame = True

            cv2.imshow(window, frame)
            if preview_key(window) in QUIT_KEYS:
                break
    finally:
        # These resources have separate owners. Releasing the capture frees
        # the device, and destroying the windows cleans up the preview.
        capture.release()
        cv2.destroyAllWindows()


def verify_reopen(camera_index: int = 0) -> None:
    # A second handle tests whether the first handle released the device. It
    # also needs cleanup if open raises or returns a failure result.
    reopened = cv2.VideoCapture()
    try:
        if not reopened.open(camera_index, cv2.CAP_ANY) or not reopened.isOpened():
            raise RuntimeError(f"Camera {camera_index} could not be reopened.")
        print(f"Camera {camera_index} reopened successfully.")
    finally:
        reopened.release()


if __name__ == "__main__":
    run_camera_feed()
    verify_reopen()
