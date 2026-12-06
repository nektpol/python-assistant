"""Exercise 8.3: feed ordered camera frames to same-thread landmark inference."""

import argparse
from pathlib import Path

import cv2

from Exercises.Chapter2.Solutions.CameraSubsystem import CameraConfiguration, CameraSubsystem
from Exercises.Chapter2.Solutions.Preview import QUIT_KEYS, draw_lines, preview_key
from .Exercise2 import as_media_image, create_landmarker, draw_result, load_mediapipe


def next_timestamp_ms(received_ns: int, previous_ms: int) -> int:
    # VIDEO mode requires strictly increasing millisecond timestamps. A
    # fast pair of receipts can round to the same ms, so advance by one if needed.
    return max(received_ns // 1_000_000, previous_ms + 1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--frames", type=int, help="stop after this many received frames")
    parser.add_argument("--no-preview", action="store_true")
    args = parser.parse_args()
    if args.frames is not None and args.frames <= 0:
        parser.error("--frames must be positive")
    mp = load_mediapipe()
    settings = CameraConfiguration(camera_index=args.camera, target_fps=30)
    last_ms = -1
    processed = 0
    frames_with_hands = 0
    window = "Hand landmarks - Q or Escape to exit"

    try:
        # The model and camera have independent ownership. A failure during
        # inference still releases both resources through their context blocks.
        with create_landmarker(mp, args.model, video=True) as landmarker, CameraSubsystem(settings) as camera:
            while args.frames is None or processed < args.frames:
                frame = camera.read()
                last_ms = next_timestamp_ms(frame.timestamp_ns, last_ms)
                result = landmarker.detect_for_video(as_media_image(mp, frame.image), last_ms)
                processed += 1
                frames_with_hands += bool(result.hand_landmarks)
                if not args.no_preview:
                    draw_result(frame.image, result)
                    draw_lines(frame.image, [f"Hands: {len(result.hand_landmarks)}", "Q or Escape: exit"])
                    cv2.imshow(window, frame.image)
                    if preview_key(window) in QUIT_KEYS:
                        break
    finally:
        if not args.no_preview:
            cv2.destroyAllWindows()
    print(f"Processed {processed} ordered frames; {frames_with_hands} contained output landmarks.")


if __name__ == "__main__":
    main()
