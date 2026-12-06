"""Exercise 6.2: follow a point through crop, mirror, and letterbox."""

import cv2
import numpy as np

from Exercises.Chapter4.Solutions.Exercise1 import MARKER, MARKER_COLOR, ROI, build_scene, crop_roi
from Exercises.Chapter4.Solutions.Exercise4 import letterbox


def main() -> None:
    source = build_scene()
    crop = crop_roi(source, ROI)
    left, top, _, _ = ROI
    crop_width = crop.shape[1]
    flipped = cv2.flip(crop, 1)
    canvas, fit = letterbox(flipped, (320, 320))

    # Work in continuous edge coordinates so the center of the marked pixel
    # stays centered through scaling. The crop moves the local origin.
    original = MARKER[0] + .5, MARKER[1] + .5
    in_crop = original[0] - left, original[1] - top

    # In edge coordinates, reflection maps x to width - x. Starting at a
    # pixel center x + .5 yields (width - 1 - x) + .5 as expected.
    mirrored = crop_width - in_crop[0], in_crop[1]
    target = fit.to_canvas(mirrored)
    print(f"Source {original} -> crop {in_crop} -> mirror {mirrored} -> canvas {target}")

    # Undo the steps in the reverse order. Stop if the point belongs to a
    # padding bar because there is no corresponding source image sample.
    candidate = fit.to_source(target)
    if candidate is None:
        raise AssertionError("The transformed marker landed in padding.")
    restored = crop_width - candidate[0] + left, candidate[1] + top
    if not np.allclose(restored, original):
        raise AssertionError("Coordinate round trip changed the marker.")
    if tuple(canvas[int(target[1]), int(target[0])]) != MARKER_COLOR:
        raise AssertionError("The predicted location should be inside the green marker.")
    print(f"Restored {restored}; top-strip sample maps to {fit.to_source((.5, .5))}")

    try:
        cv2.imshow("Crop, mirror, and fit", canvas)
        cv2.waitKey(0)
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
