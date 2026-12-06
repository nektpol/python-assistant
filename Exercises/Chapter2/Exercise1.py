import cv2


def run_camera_feed(camera_index: int = 0) -> None:
    # Open your primary camera using OpenCV
    cap = cv2.VideoCapture(camera_index)

    # Verify that the camera was initialized successfully
    if not cap.isOpened():
        cap.release()
        raise RuntimeError(f"Could not open camera at index {camera_index}")

    window_name = "Live Camera Feed (Press 'Q' or 'Esc' to quit)"

    try:
        # Continuously acquire and display frames
        while True:
            ret, frame = cap.read()

            # Handle unsuccessful frame acquisition safely
            if not ret or frame is None:
                print("[WARNING] Failed to grab frame. Exiting stream...")
                break

            cv2.imshow(window_name, frame)

            # Exit the application when Q or Escape is pressed
            # & 0xFF masks the keycode to the lowest 8 bits for cross-platform compatibility
            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), ord("Q"), 27):  # 27 is the ASCII code for Escape
                print("[INFO] Exit key pressed.")
                break

    finally:
        # Release the camera and destroy the preview windows
        cap.release()
        cv2.destroyAllWindows()
        print("[INFO] Camera released and windows destroyed.")


if __name__ == "__main__":
    run_camera_feed(0)

    # Verify that the camera can be reopened after the application exits
    test_cap = cv2.VideoCapture(0)
    if test_cap.isOpened():
        print("[SUCCESS] Camera reopened cleanly after exit!")
        test_cap.release()
    else:
        print("[ERROR] Camera could not be reopened.")
