import cv2
from jarvis.camera import CameraConfiguration, CameraSubsystem
from jarvis.hand_tracking import load_mediapipe, create_landmarker, next_timestamp_ms, as_media_image, draw_result
from jarvis.preview import QUIT_KEYS,MODE_KEYS, draw_lines, preview_key

def main() -> None:
    colored_mode = True
    mp = load_mediapipe()
    settings = CameraConfiguration(camera_index=0, target_fps=30)
    last_ms = -1
    processed = 0
    frames_with_hands = 0
    window = "Hand landmarks - Q or Escape to exit"

    try:
        with (
            create_landmarker(mp, video=True) as landmarker, 
            CameraSubsystem(settings) as camera
        ):
            print("Camera opened:", camera.isOpened())

            while True:
                frame = camera.read()

                last_ms = next_timestamp_ms(frame.timestamp_ns, last_ms)
                result = landmarker.detect_for_video(as_media_image(mp, frame.image), last_ms)
                processed += 1
                frames_with_hands += bool(result.hand_landmarks)

                draw_result(frame.image, result)
                draw_lines(frame.image, [f"Hands: {len(result.hand_landmarks)}", "Q or Escape: exit"])

                cv2.imshow(window, frame.image)

                key = preview_key(window)
                if key in QUIT_KEYS:
                    break
                if key in MODE_KEYS:
                    colored_mode = not colored_mode

                if not colored_mode:
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    except (RuntimeError, ValueError) as error:
            print(f"Caught exception outside block: {error}")

    finally:
        cv2.destroyAllWindows()
        print(f"Processed {processed} ordered frames; {frames_with_hands} contained output landmarks.")



if __name__ == "__main__":
    main()