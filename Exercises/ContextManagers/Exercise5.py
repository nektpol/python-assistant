import cv2


class CameraCapture:
    # Accept the camera index as a constructor parameter
    def __init__(self, camera_index: int = 0):
        self.camera_index = camera_index
        self.cap: cv2.VideoCapture | None = None

    def __enter__(self) -> cv2.VideoCapture:
        # Wrap OpenCV VideoCapture
        self.cap = cv2.VideoCapture(self.camera_index)

        # Validate that the camera opened successfully
        if not self.cap.isOpened():
            self.cap.release()
            raise RuntimeError(f"Failed to open camera at index {self.camera_index}")

        # Return the capture object from __enter__
        return self.cap

    def __exit__(self, exc_type, exc_val, exc_tb):
        # Release the camera in __exit__
        if self.cap is not None:
            self.cap.release()
            print(f"[INFO] Camera {self.camera_index} released cleanly.")

        # Do not suppress exceptions
        return False


# --- Test cleanup by deliberately raising an exception during capture ---

cam = CameraCapture(0)

try:
    with cam as capture:
        print("Camera opened:", capture.isOpened())  # Expected: True
        ret, frame = capture.read()
        if not ret:
            raise RuntimeError("Failed to read frame from camera.")

        # Deliberately trigger an error mid-capture
        raise ValueError("Simulated processing failure!")

except (RuntimeError, ValueError) as e:
    print(f"Caught exception outside block: {e}")

# Verify the underlying VideoCapture resource is closed
if cam.cap is not None:
    print("Camera still opened after block?", cam.cap.isOpened())  # Expected: False
