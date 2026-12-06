"""Exercise 8.2: run a MediaPipe Hand Landmarker on one local still image."""

import argparse
from pathlib import Path

import cv2

from Exercises.Chapter1.Solutions.Exercise1 import load_color
from .Exercise1 import overlay


def load_mediapipe():
    # Keep the optional backend out of imports for the other exercises. The
    # course page gives an isolated uv command for the tested Windows setup.
    try:
        import mediapipe as mp
    except ImportError as error:
        raise RuntimeError("Run this exercise using the Chapter 8 MediaPipe environment.") from error
    return mp


def create_landmarker(mp, path: Path, *, video: bool):
    if not path.is_file():
        raise FileNotFoundError(f"Hand Landmarker model not found: {path}")
    vision = mp.tasks.vision
    mode = vision.RunningMode.VIDEO if video else vision.RunningMode.IMAGE
    options = vision.HandLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_path=str(path)),
                                          running_mode=mode, num_hands=2)
    return vision.HandLandmarker.create_from_options(options)


def as_media_image(mp, bgr):
    # Previous chapters used OpenCV's BGR layout. SRGB expects ordered RGB
    # samples, so reorder the bytes before constructing the MediaPipe image.
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    return mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)


def draw_result(bgr, result) -> None:
    # The result contains one list per hand. An empty list is normal when
    # the model has no usable hand. The overlay goes onto the BGR preview.
    for hand in result.hand_landmarks:
        overlay(bgr, [(point.x, point.y) for point in hand])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--no-preview", action="store_true")
    args = parser.parse_args()
    mp = load_mediapipe()
    source = load_color(args.image)
    with create_landmarker(mp, args.model, video=False) as landmarker:
        result = landmarker.detect(as_media_image(mp, source))
    print(f"Detected {len(result.hand_landmarks)} hand(s); per-hand counts: "
          f"{[len(hand) for hand in result.hand_landmarks]}")
    if args.no_preview:
        return
    draw_result(source, result)
    try:
        cv2.imshow("Still-image hand landmarks", source)
        cv2.waitKey(0)
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
