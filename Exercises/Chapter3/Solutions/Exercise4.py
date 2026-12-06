"""Exercise 3.4: profile preview-only, grayscale, and HSV frame loops."""

import argparse
from collections.abc import Callable
from dataclasses import dataclass
from statistics import mean
from time import perf_counter_ns

import cv2
import numpy as np

from Exercises.Chapter1.Solutions.Exercise1 import load_color
from Exercises.Chapter2.Solutions.CameraSubsystem import CameraConfiguration, CameraError, CameraSubsystem
from Exercises.Chapter2.Solutions.Preview import QUIT_KEYS, preview_key


WINDOW = "Chapter 3 - conversion timings"
MODES = (("Preview only", None), ("Grayscale", cv2.COLOR_BGR2GRAY), ("HSV", cv2.COLOR_BGR2HSV))


@dataclass(frozen=True)
class FrameTiming:
    read_ns: int
    conversion_ns: int
    preview_conversion_ns: int
    display_ns: int
    loop_ns: int


def run_mode(read_frame: Callable[[], np.ndarray], expected_shape: tuple[int, ...],
             conversion: int | None, warmup: int, samples: int) -> list[FrameTiming] | None:
    timings: list[FrameTiming] = []
    for index in range(warmup + samples):
        start = perf_counter_ns()
        bgr = read_frame()
        after_read = perf_counter_ns()

        # A change in dimensions would change the amount of work. Stop and
        # report it rather than comparing timings for different frame sizes.
        if bgr.shape != expected_shape or bgr.dtype != np.uint8:
            raise RuntimeError(f"Frame changed to {bgr.shape}, {bgr.dtype} during profiling.")
        conversion_start = perf_counter_ns()

        # The baseline has no conversion. In that case the input goes
        # directly to the preview and conversion cost is recorded as zero.
        processed = cv2.cvtColor(bgr, conversion) if conversion is not None else bgr
        after_conversion = perf_counter_ns()

        # A gray plane can be presented directly. HSV needs a separate
        # conversion to appear as normal colors in a BGR preview window.
        use_preview_conversion = conversion == cv2.COLOR_BGR2HSV
        preview = cv2.cvtColor(processed, cv2.COLOR_HSV2BGR) if use_preview_conversion else processed
        after_preview_conversion = perf_counter_ns()

        cv2.imshow(WINDOW, preview)
        key = preview_key(WINDOW)
        end = perf_counter_ns()

        if key in QUIT_KEYS:
            return None

        # Warm-up runs through the very same operations. It initializes the
        # preview and conversion machinery but adds no statistical samples.
        if index >= warmup:
            timings.append(FrameTiming(
                read_ns=after_read - start,
                conversion_ns=after_conversion - conversion_start if conversion is not None else 0,
                preview_conversion_ns=after_preview_conversion - after_conversion if use_preview_conversion else 0,
                display_ns=end - after_preview_conversion,
                loop_ns=end - start,
            ))
    return timings


def compare_modes(read_frame: Callable[[], np.ndarray], shape: tuple[int, ...], warmup: int, samples: int) -> None:
    if len(shape) != 3 or shape[2] != 3:
        raise RuntimeError(f"Expected a three-channel BGR input, received {shape}.")
    print(f"Observed input: {shape[1]} x {shape[0]} BGR uint8")
    print(f"Warm-up: {warmup} frames per mode. Timed: {samples} frames per mode.")
    print(f"{'Mode':<15} {'Read ms':>9} {'Convert ms':>11} {'HSV preview ms':>15} "
          f"{'Display ms':>11} {'Loop ms':>10} {'Loop FPS':>10}")

    loop_means = {}
    for label, conversion in MODES:
        result = run_mode(read_frame, shape, conversion, warmup, samples)
        if result is None:
            print("Stopped early. Only rows with all requested samples are shown.")
            return

        # Average the measured stage durations. Compute FPS from the elapsed
        # duration for the whole sample rather than averaging per-frame FPS.
        read_ms = mean(sample.read_ns for sample in result) / 1e6
        conversion_ms = mean(sample.conversion_ns for sample in result) / 1e6
        preview_ms = mean(sample.preview_conversion_ns for sample in result) / 1e6
        display_ms = mean(sample.display_ns for sample in result) / 1e6
        loop_ms = mean(sample.loop_ns for sample in result) / 1e6
        throughput = len(result) * 1e9 / sum(sample.loop_ns for sample in result)
        loop_means[label] = loop_ms
        print(f"{label:<15} {read_ms:9.3f} {conversion_ms:11.3f} {preview_ms:15.3f} "
              f"{display_ms:11.3f} {loop_ms:10.3f} {throughput:10.2f}")

    baseline = loop_means["Preview only"]
    differences = {label: loop_ms - baseline for label, loop_ms in loop_means.items() if label != "Preview only"}
    largest = max(differences, key=lambda label: abs(differences[label]))
    print(f"Largest mean-loop change from preview-only: {largest}, {differences[largest]:+.3f} ms.")
    print("Compare the individual stage means. Camera read time can vary and display time includes GUI events.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--still", action="store_true", help="repeat the course still image instead of opening the camera")
    parser.add_argument("--warmup", type=int, default=10)
    parser.add_argument("--samples", type=int, default=60)
    args = parser.parse_args()
    if args.warmup < 0 or args.samples <= 0:
        parser.error("warm-up must be nonnegative and sample count must be positive")

    camera = CameraSubsystem(CameraConfiguration())
    use_camera = not args.still
    try:
        if use_camera:
            try:
                camera.open()
                observed_frame = camera.read().image
                settings = camera.get_settings()
            except CameraError as error:
                # Close a partially usable source before switching inputs.
                # The comparison below always uses one source for all modes.
                camera.close()
                use_camera = False
                print(f"Camera unavailable: {error} Using the course still image.")

        if use_camera:
            print(f"Source: camera, {settings.backend} ({settings.fps:.2f} FPS reported)")

            def read_frame() -> np.ndarray:
                return camera.read().image
        else:
            observed_frame = load_color()
            print("Source: one still image reused for every iteration")

            def read_frame() -> np.ndarray:
                # Reuse the same image. All conversions allocate their own
                # outputs, so the baseline pixels stay identical every time.
                return observed_frame

        compare_modes(read_frame, observed_frame.shape, args.warmup, args.samples)
    finally:
        camera.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
