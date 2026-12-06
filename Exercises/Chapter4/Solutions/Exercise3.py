"""Exercise 4.3: compose an affine rotation and translation, then fit the output."""

import cv2
import numpy as np

from .Exercise1 import MARKER, MARKER_COLOR, build_scene


def transform_points(matrix: np.ndarray, points: np.ndarray) -> np.ndarray:
    # Each input row is an (x, y) point. The first two columns of the affine
    # matrix contain the linear part, and the final column adds translation.
    return points @ matrix[:, :2].T + matrix[:, 2]


def expanded_canvas(matrix: np.ndarray, size: tuple[int, int]) -> tuple[np.ndarray, tuple[int, int]]:
    width, height = size

    # A pixel centered at x=0 spans -0.5 to +0.5. Transform the outer
    # edges of the pixel cells so the new canvas includes the complete image.
    corners = np.array([[-.5, -.5], [width - .5, -.5],
                        [-.5, height - .5], [width - .5, height - .5]])
    mapped_corners = transform_points(matrix, corners)

    # Choose the first output pixel center and the exclusive end in the old
    # destination coordinates. Rounding outward retains every transformed edge.
    first_center = np.floor(mapped_corners.min(axis=0) + .5).astype(int)
    end_center = np.ceil(mapped_corners.max(axis=0) + .5).astype(int)
    output_width, output_height = (end_center - first_center).tolist()

    # Move the first retained center to (0, 0). Copy the matrix so the
    # fixed-canvas experiment can still use its original translation.
    adjusted = matrix.copy()
    adjusted[:, 2] -= first_center
    return adjusted, (output_width, output_height)


def main() -> None:
    source = build_scene()
    height, width = source.shape[:2]
    center = ((width - 1) / 2, (height - 1) / 2)

    # The center lies halfway between the first and last pixel centers. With
    # scale 1, the rotation matrix holds distances about that point constant.
    rotation = cv2.getRotationMatrix2D(center, 27, 1.0)
    rotation3 = np.vstack((rotation, (0.0, 0.0, 1.0)))
    translation3 = np.array([[1.0, 0.0, 48.0], [0.0, 1.0, -22.0], [0.0, 0.0, 1.0]])

    # With column vectors, the rightmost matrix acts first. Composing before
    # warping performs only one resampling pass on the source pixels.
    combined = (translation3 @ rotation3)[:2]
    reverse = (rotation3 @ translation3)[:2]
    point = np.array([MARKER], dtype=float)
    fixed_point = transform_points(combined, point)[0]
    reverse_point = transform_points(reverse, point)[0]
    print(f"Marker {MARKER} -> rotate then translate: {fixed_point.round(2)}")
    print(f"Marker {MARKER} -> translate then rotate: {reverse_point.round(2)}")

    # Pass a forward source-to-destination matrix. With normal flags OpenCV
    # works backward from each destination pixel to find its input sample.
    fixed = cv2.warpAffine(source, combined, (width, height), flags=cv2.INTER_LINEAR,
                           borderMode=cv2.BORDER_CONSTANT, borderValue=(12, 16, 22))
    larger_matrix, larger_size = expanded_canvas(combined, (width, height))
    expanded = cv2.warpAffine(source, larger_matrix, larger_size, flags=cv2.INTER_LINEAR,
                              borderMode=cv2.BORDER_CONSTANT, borderValue=(12, 16, 22))
    expanded_point = transform_points(larger_matrix, point)[0]
    print(f"Fixed canvas: {width} x {height} | fitted canvas: {larger_size}")
    print(f"Marker in expanded canvas: {expanded_point.round(2)}")

    # The marker is a solid disk, so the center's rotated, rounded location
    # still lands on its exact color despite interpolation around its edges.
    sample_x, sample_y = np.rint(expanded_point).astype(int)
    if tuple(expanded[sample_y, sample_x]) != MARKER_COLOR:
        raise AssertionError("Expected the marker color at the transformed point.")

    try:
        cv2.imshow("Original target", source)
        cv2.imshow("Rotate then translate - fixed canvas", fixed)
        cv2.imshow("Rotate then translate - fitted canvas", expanded)
        cv2.waitKey(0)
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
