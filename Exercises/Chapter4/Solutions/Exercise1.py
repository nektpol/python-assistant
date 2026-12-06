"""Exercise 4.1: crop and mirror an image without losing track of a marker."""

import cv2
import numpy as np


ROI = (40, 35, 280, 205)  # (left, top, right, bottom), with exclusive right/bottom.
MARKER = (84, 73)         # (x, y) in the original image, not NumPy row/column order.
MARKER_COLOR = (40, 230, 65)


def build_scene() -> np.ndarray:
    # Make the image asymmetric so every flip is easy to recognize. A generated
    # target also gives us a marker whose original position is known exactly.
    image = np.full((240, 320, 3), (36, 31, 25), dtype=np.uint8)
    cv2.rectangle(image, (8, 8), (311, 231), (140, 110, 75), 2)
    cv2.circle(image, MARKER, 12, MARKER_COLOR, -1)
    cv2.circle(image, (206, 144), 28, (235, 105, 45), 3)
    cv2.arrowedLine(image, (130, 63), (238, 70), (230, 216, 190), 3, tipLength=.24)
    return image


def crop_roi(image: np.ndarray, bounds: tuple[int, int, int, int]) -> np.ndarray:
    left, top, right, bottom = bounds
    height, width = image.shape[:2]

    # NumPy accepts negative indices and silently truncates some slices. Reject
    # invalid coordinates here so a mistake cannot produce a different ROI.
    if not (0 <= left < right <= width and 0 <= top < bottom <= height):
        raise ValueError(f"ROI {bounds} must fit inside the {width} x {height} image.")
    # Slicing uses y first, x second. This returns a view into the source pixels.
    return image[top:bottom, left:right]


def main() -> None:
    image = build_scene()
    left, top, _, _ = ROI
    roi = crop_roi(image, ROI)

    # A crop moves the local origin to its upper-left corner. Subtract that
    # corner before using the marker in the new, smaller coordinate system.
    roi_x, roi_y = MARKER[0] - left, MARKER[1] - top
    roi_height, roi_width = roi.shape[:2]
    expected_size = (ROI[2] - left, ROI[3] - top)
    print(f"ROI shape: {roi.shape}; expected dimensions: {expected_size}")
    if (roi_width, roi_height) != expected_size:
        raise AssertionError("Cropped dimensions do not match the requested ROI.")
    print(f"Source marker {MARKER} -> cropped marker ({roi_x}, {roi_y})")

    # cv2.flip(..., 1) reverses columns. Column 0 lands at width - 1, so a
    # general column x lands at width - 1 - x. Row indices do not move.
    mirrored = cv2.flip(roi, 1)
    flipped_x = roi_width - 1 - roi_x
    print(f"Horizontal flip -> marker ({flipped_x}, {roi_y})")
    if tuple(mirrored[roi_y, flipped_x]) != MARKER_COLOR:
        raise AssertionError("Expected the marker color at the predicted mirrored location.")

    # Editing a slice edits the original. Make an owned copy before decorating
    # the crop, then check whether the original marker is still intact.
    annotated = roi.copy()
    cv2.circle(annotated, (roi_x, roi_y), 4, (0, 0, 255), -1)
    print(f"Crop shares source memory: {np.shares_memory(image, roi)}")
    print(f"Annotated copy shares source memory: {np.shares_memory(image, annotated)}")
    if tuple(image[MARKER[1], MARKER[0]]) != MARKER_COLOR:
        raise AssertionError("Annotating the crop should leave the source marker intact.")

    # Use a second copy for the guide rectangle. OpenCV rectangles include
    # both ends, so mark the last included pixel at right - 1, bottom - 1.
    guide = image.copy()
    cv2.rectangle(guide, (left, top), (ROI[2] - 1, ROI[3] - 1), (255, 255, 255), 1)
    try:
        cv2.imshow("Source and ROI", guide)
        cv2.imshow("Cropped view", roi)
        cv2.imshow("Independent annotated crop", annotated)
        cv2.imshow("Horizontally mirrored crop", mirrored)
        cv2.waitKey(0)
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
