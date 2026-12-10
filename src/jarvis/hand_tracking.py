from pathlib import Path
import numpy as np
import cv2

model_path = Path(__file__).resolve().parent / "models" / "hand_landmarker.task"

LANDMARK_XY = ((.51, .84), (.42, .73), (.36, .65), (.30, .58), (.25, .51),
               (.40, .58), (.38, .44), (.37, .33), (.36, .23), (.50, .54),
               (.50, .38), (.50, .26), (.50, .16), (.60, .57), (.62, .43),
               (.63, .33), (.64, .25), (.69, .62), (.73, .52), (.76, .45), (.78, .39))
CHAINS = ((0, 1, 2, 3, 4), (0, 5, 6, 7, 8), (0, 9, 10, 11, 12),
          (0, 13, 14, 15, 16), (0, 17, 18, 19, 20), (5, 9, 13, 17))


def pixel_point(x: float, y: float, width: int, height: int) -> tuple[int, int] | None:
    # Multiplication uses the matching frame axis. A point outside the frame
    # is left undrawn. Clamping it would move an invisible point to the border.
    return (int(x * width), int(y * height)) if 0 <= x < 1 and 0 <= y < 1 else None


def overlay(image: np.ndarray, landmarks: list[tuple[float, float]]) -> None:
    if len(landmarks) != 21:
        raise ValueError(f"Expected 21 landmarks, received {len(landmarks)}.")
    height, width = image.shape[:2]
    points = [pixel_point(x, y, width, height) for x, y in landmarks]
    for chain in CHAINS:
        for start, end in zip(chain, chain[1:]):
            if points[start] is not None and points[end] is not None:
                cv2.line(image, points[start], points[end], (90, 205, 255), 2)
    for index, point in enumerate(points):
        if point is None:
            continue
        cv2.circle(image, point, 4, (60, 235, 115), -1)
        if index in (0, 4, 8, 12, 16, 20):
            cv2.putText(image, str(index), (point[0] + 5, point[1] - 4), cv2.FONT_HERSHEY_SIMPLEX,
                        .45, (240, 240, 240), 1, cv2.LINE_AA)


def load_mediapipe():
    # Keep the optional backend out of imports for the other exercises. The
    # course page gives an isolated uv command for the tested Windows setup.
    try:
        import mediapipe as mp
    except ImportError as error:
        raise RuntimeError("Run this exercise using the Chapter 8 MediaPipe environment.") from error
    return mp


def create_landmarker(mp, *, video: bool):
    if not model_path.is_file():
        raise FileNotFoundError(f"Hand Landmarker model not found: {model_path}")
    vision = mp.tasks.vision
    mode = vision.RunningMode.VIDEO if video else vision.RunningMode.IMAGE
    options = vision.HandLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_path=str(model_path)),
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

def next_timestamp_ms(received_ns: int, previous_ms: int) -> int:
    # VIDEO mode requires strictly increasing millisecond timestamps. A
    # fast pair of receipts can round to the same ms, so advance by one if needed.
    return max(received_ns // 1_000_000, previous_ms + 1)