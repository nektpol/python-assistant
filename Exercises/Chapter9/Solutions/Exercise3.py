"""Exercise 9.3: recover original points from padded, mirrored input coordinates."""

import numpy as np

from Exercises.Chapter4.Solutions.Exercise4 import Letterbox, letterbox
from Exercises.Chapter8.Solutions.Exercise1 import LANDMARK_XY


def restore(point: tuple[float, float], fit: Letterbox, mirrored: bool) -> tuple[float, float] | None:
    output_width = fit.left + fit.fitted[0] + fit.right
    output_height = fit.top + fit.fitted[1] + fit.bottom
    # A model's normalized positions are measured in the image it saw.
    # Undo the fit after using that image's dimensions to recover edge units.
    fitted_space = (point[0] * output_width, point[1] * output_height)
    original = fit.to_source(fitted_space)
    if original is None:
        return None
    x, y = original
    return (fit.source[0] - x if mirrored else x), y


def main() -> None:
    source_width, source_height = 1280, 720
    _, fit = letterbox(np.zeros((source_height, source_width, 3), dtype=np.uint8))
    for tip in (4, 8, 12, 16, 20):
        x, y = np.array(LANDMARK_XY[tip]) * (source_width, source_height)

        # Simulate the model observing a mirror of the frame followed by a
        # square fit. Then run the inverse procedure a real consumer would use.
        target_x, target_y = fit.to_canvas((source_width - x, y))
        model_point = (target_x / 640, target_y / 640)
        source_point = restore(model_point, fit, mirrored=True)
        if source_point is None or not np.allclose(source_point, (x, y)):
            raise AssertionError("Landmark did not round-trip to the original frame.")
        print(f"Tip {tip:2}: model {model_point} -> original {source_point}")
    assert restore((.5, .05), fit, mirrored=True) is None
    print("A model-space point inside a padding bar is rejected.")


if __name__ == "__main__":
    main()
