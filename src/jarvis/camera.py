from contextlib import contextmanager
import cv2


@contextmanager
def CameraCapture(camera_index: int = 0):
    camera_index = camera_index
    capture: cv2.VideoCapture | None = None
    try:
        # Wrap OpenCV VideoCapture
        capture = cv2.VideoCapture(camera_index)

        # Validate that the camera opened successfully
        if not capture.isOpened():
            raise RuntimeError(f"Failed to open camera at index {camera_index}")
        
        yield capture

    finally:
        if capture is not None:
            capture.release()
            print(f"[INFO] Camera {camera_index} released cleanly.")
        


