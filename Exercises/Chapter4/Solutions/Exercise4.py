"""Exercise 4.4: fit camera frames into a fixed canvas and map points back."""

import argparse
from collections.abc import Callable
from dataclasses import dataclass
from time import perf_counter_ns

import cv2
import numpy as np

from Exercises.Chapter1.Solutions.Exercise1 import load_color
from Exercises.Chapter2.Solutions.CameraSubsystem import CameraConfiguration, CameraError, CameraSubsystem
from Exercises.Chapter2.Solutions.PerformanceMonitor import PerformanceMonitor
from Exercises.Chapter2.Solutions.Preview import QUIT_KEYS, draw_lines, preview_key

from .Exercise2 import fit_size


TARGET_SIZE = (640, 640)
WINDOW = "Chapter 4 - square camera input"


@dataclass(frozen=True)
class Letterbox:
    source: tuple[int, int]
    fitted: tuple[int, int]
    left: int
    top: int
    right: int
    bottom: int

    @property
    def scales(self) -> tuple[float, float]:
        # Rounding fitted dimensions to whole pixels can give the two axes
        # slightly different effective scales. Derive both from the actual fit.
        return self.fitted[0] / self.source[0], self.fitted[1] / self.source[1]

    def to_canvas(self, point: tuple[float, float]) -> tuple[float, float]:
        # Coordinates here measure continuous distances from the outer image
        # edge. The center of pixel (x, y) is at (x + .5, y + .5).
        x, y = point
        if not (0 <= x < self.source[0] and 0 <= y < self.source[1]):
            raise ValueError(f"Point {point} is outside the source image.")
        scale_x, scale_y = self.scales
        return self.left + x * scale_x, self.top + y * scale_y

    def to_source(self, point: tuple[float, float]) -> tuple[float, float] | None:
        # Remove the padding before undoing the scale. A point in a bar
        # represents no source content, so return None for it.
        x, y = point[0] - self.left, point[1] - self.top
        if not (0 <= x < self.fitted[0] and 0 <= y < self.fitted[1]):
            return None
        scale_x, scale_y = self.scales
        return x / scale_x, y / scale_y


def letterbox(frame: np.ndarray, target: tuple[int, int] = TARGET_SIZE) -> tuple[np.ndarray, Letterbox]:
    if frame.ndim != 3 or frame.shape[2] != 3 or frame.size == 0:
        raise ValueError("Letterboxing requires a nonempty three-channel image.")

    source_width, source_height = frame.shape[1], frame.shape[0]
    fitted_width, fitted_height = fit_size((source_width, source_height), target)
    horizontal_gap = target[0] - fitted_width
    vertical_gap = target[1] - fitted_height

    # Split the extra pixels evenly. An odd gap leaves one extra pixel on
    # the right or bottom, so record all four amounts rather than guessing.
    left, top = horizontal_gap // 2, vertical_gap // 2
    right, bottom = horizontal_gap - left, vertical_gap - top
    geometry = Letterbox((source_width, source_height), (fitted_width, fitted_height), left, top, right, bottom)

    # Area interpolation is a useful starting point for reductions. Linear
    # interpolation is a common default for enlargements.
    shrinking = fitted_width < source_width or fitted_height < source_height
    resized = cv2.resize(frame, geometry.fitted, interpolation=cv2.INTER_AREA if shrinking else cv2.INTER_LINEAR)
    canvas = cv2.copyMakeBorder(resized, top, bottom, left, right, cv2.BORDER_CONSTANT, value=(24, 24, 24))
    return canvas, geometry


def verify_orientation_examples() -> None:
    # These synthetic inputs work without a camera. They also produce an odd
    # gap, so the checks catch a one-pixel error when splitting the padding.
    examples = [((129, 72), (640, 357), (0, 141, 0, 142)),
                ((72, 129), (357, 640), (141, 0, 142, 0))]
    for (width, height), fitted, padding in examples:
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        canvas, fit = letterbox(frame)
        if (canvas.shape[:2] != TARGET_SIZE[::-1] or fit.fitted != fitted or
                (fit.left, fit.top, fit.right, fit.bottom) != padding):
            raise AssertionError(f"Unexpected geometry for the {width} x {height} test image.")
        print(f"Checked {width} x {height} -> {fit.fitted}; padding L/T/R/B {padding}")


def run_preview(frame: np.ndarray, read_frame: Callable[[], np.ndarray], source_label: str) -> None:
    monitor = PerformanceMonitor(history_size=60)
    previous_source = None
    while True:
        # The next frame arrives outside this timed block. Capture, overlay,
        # and events therefore do not contribute to the transformation cost.
        start = perf_counter_ns()
        canvas, fit = letterbox(frame)
        duration_ns = perf_counter_ns() - start

        if fit.source != previous_source:
            print(f"{source_label}: input {fit.source}, fitted {fit.fitted}, canvas {TARGET_SIZE}, "
                  f"padding L/T/R/B {(fit.left, fit.top, fit.right, fit.bottom)}")
            previous_source = fit.source
            monitor.reset()

            # Use a known input pixel center to verify a round trip. Testing
            # the floating-point coordinates happens before rounding for GUI.
            source_point = (fit.source[0] // 2 + .5, fit.source[1] // 2 + .5)
            output_point = fit.to_canvas(source_point)
            recovered = fit.to_source(output_point)
            if recovered is None or not np.allclose(recovered, source_point):
                raise AssertionError("Coordinate round trip failed.")
            print(f"Pixel center {source_point} -> {output_point} -> {recovered}")

            # Pick the center of the outer padding pixel when a bar exists.
            # With no padding the whole canvas corresponds to source content.
            if fit.left:
                padding_point = (.5, fit.top + .5)
            elif fit.top:
                padding_point = (fit.left + .5, .5)
            elif fit.right:
                padding_point = (TARGET_SIZE[0] - .5, fit.top + .5)
            elif fit.bottom:
                padding_point = (fit.left + .5, TARGET_SIZE[1] - .5)
            else:
                padding_point = None
            if padding_point is not None:
                if fit.to_source(padding_point) is not None:
                    raise AssertionError("Padding should not map into the source.")
                print(f"Padding sample {padding_point} has no source point.")

        if duration_ns > 0:
            monitor.record(duration_ns)
        stats = monitor.get_statistics()

        # Draw on the new canvas rather than on the source frame, which can
        # be reused unchanged in still-image mode. The calculation above uses
        # edge coordinates, so int selects the pixel containing the marker.
        cv2.circle(canvas, (int(output_point[0]), int(output_point[1])), 6, (40, 220, 80), 2)
        lines = [source_label, f"Input {fit.source} -> fit {fit.fitted} -> canvas {TARGET_SIZE}"]
        if stats is not None:
            lines.append(f"Transformation mean: {stats.mean_ms:.3f} ms ({stats.samples} frames)")
        lines.append("Q or Escape: exit")
        draw_lines(canvas, lines)
        cv2.imshow(WINDOW, canvas)
        if preview_key(WINDOW) in QUIT_KEYS:
            return
        frame = read_frame()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--still", action="store_true", help="use the course image in place of a camera")
    args = parser.parse_args()
    verify_orientation_examples()

    camera = CameraSubsystem(CameraConfiguration())
    try:
        # Acquire a known entry frame first. A failed initialization or first
        # read can fall back to the same workflow with a repeatable still image.
        if not args.still:
            try:
                camera.open()
                first_frame = camera.read().image
                backend = camera.get_settings().backend
            except CameraError as error:
                camera.close()
                print(f"Camera unavailable: {error} Using the course image.")
            else:
                run_preview(first_frame, lambda: camera.read().image, f"Camera ({backend})")
                return

        still = load_color()
        run_preview(still, lambda: still, "Course still image")
    finally:
        camera.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
