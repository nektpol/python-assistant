"""Exercise 2.4: compare camera modes and preserve the full run in a log."""

import argparse
from dataclasses import dataclass, field
from datetime import datetime
from math import isfinite
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter, sleep

import cv2

from .Exercise2 import reported_mode, request_mode


BACKENDS = {"dshow": cv2.CAP_DSHOW, "msmf": cv2.CAP_MSMF}
SIZES = ((640, 360), (640, 480), (960, 540), (1280, 720), (1920, 1080))
FRAME_RATES = (30, 60)
WARMUP_FRAMES = 10
LOG_DIR = Path(__file__).resolve().parents[2] / "Logs" / "Solutions"


@dataclass(frozen=True)
class Mode:
    backend: str
    fourcc: str | None
    size: tuple[int, int]
    fps: int


@dataclass
class Measurement:
    mode: Mode
    open_seconds: float = 0
    backend: str | None = None
    setters: list[bool] = field(default_factory=list)
    format_accepted: bool | None = None
    reported: tuple[int, int, float] | None = None
    actual_sizes: set[tuple[int, int]] = field(default_factory=set)
    frames: int = 0
    seconds: float = 0
    read_seconds: float = 0
    fourcc: str | None = None
    error: str | None = None

    @property
    def measured_fps(self) -> float | None:
        return self.frames / self.seconds if self.frames and self.seconds > 0 else None

    @property
    def mean_read_ms(self) -> float | None:
        return self.read_seconds * 1000 / self.frames if self.frames else None


def decode_fourcc(value: float) -> str:
    # OpenCV returns a numeric code. Extract the four bytes from lowest to
    # highest, then keep opaque numeric codes readable as hexadecimal.
    if not isfinite(value) or value <= 0:
        return "unavailable"
    number = int(value) & 0xFFFFFFFF
    chars = number.to_bytes(4, "little")
    return chars.decode("ascii") if all(32 <= byte <= 126 for byte in chars) else f"0x{number:08X}"


def measure_mode(index: int, mode: Mode, seconds: float) -> Measurement:
    # Reopen for every case so a previous request cannot carry settings into
    # the next one. Camera creation, warm-up, and the timed read window are
    # distinct costs and are intentionally reported separately.
    result = Measurement(mode)
    capture = cv2.VideoCapture()
    sample_start: float | None = None
    try:
        start = perf_counter()
        try:
            opened = capture.open(index, BACKENDS[mode.backend])
        finally:
            result.open_seconds = perf_counter() - start
        if not opened or not capture.isOpened():
            raise RuntimeError("could not open the camera")
        result.backend = capture.getBackendName()

        if mode.fourcc is not None:
            code = cv2.VideoWriter_fourcc(*mode.fourcc)
            try:
                result.format_accepted = capture.set(cv2.CAP_PROP_FOURCC, code)
            except cv2.error as error:
                # A rejected optional format is itself evidence. Try the
                # resolution and FPS with whatever format remains available.
                result.format_accepted = False
                print(f"  Format request raised: {error}")
        result.setters = request_mode(capture, *mode.size, mode.fps)

        # Freshly started streams can return transient frames or negotiate
        # their final settings during the initial reads. Exclude warm-up from
        # the throughput clock and inspect the report once warm-up is done.
        for _ in range(WARMUP_FRAMES):
            ok, frame = capture.read()
            if not ok or frame is None or frame.size == 0:
                raise RuntimeError("camera read failed during warm-up")
        result.reported = reported_mode(capture)

        sample_start = perf_counter()
        while perf_counter() - sample_start < seconds:
            read_start = perf_counter()
            ok, frame = capture.read()
            read_end = perf_counter()
            if not ok or frame is None or frame.size == 0:
                raise RuntimeError("camera read failed in the timed sample")

            # Count successful reads and record every distinct delivered
            # frame size. A single observed size cannot prove a stable mode.
            result.frames += 1
            result.read_seconds += read_end - read_start
            height, width = frame.shape[:2]
            result.actual_sizes.add((width, height))
        result.seconds = perf_counter() - sample_start
        result.fourcc = decode_fourcc(capture.get(cv2.CAP_PROP_FOURCC))
        if result.frames == 0:
            raise RuntimeError("the timed sample contained no frames")
    except (RuntimeError, cv2.error) as error:
        if sample_start is not None and result.seconds == 0:
            result.seconds = perf_counter() - sample_start
        result.error = str(error)
    finally:
        capture.release()
    return result


def print_result(result: Measurement) -> None:
    print(f"  Open: {result.open_seconds:.3f} s | active backend: {result.backend}")
    print(f"  Setters (W, H, FPS): {result.setters} | format setter: {result.format_accepted}")
    print(f"  Reported (W, H, FPS): {result.reported} | final FOURCC: {result.fourcc}")
    print(f"  Observed sizes: {sorted(result.actual_sizes)} | matches requested size: "
          f"{result.actual_sizes == {result.mode.size}}")
    print(f"  Frames: {result.frames} | sample: {result.seconds:.3f} s")
    if result.measured_fps is not None and result.mean_read_ms is not None:
        print(f"  Measured: {result.measured_fps:.2f} FPS | mean read: {result.mean_read_ms:.3f} ms")
    if result.error:
        print(f"  ERROR: {result.error}")


def recommend_mode(results: list[Measurement]) -> Measurement | None:
    # Prefer modes whose complete sample delivered only the requested size
    # and whose acquisition throughput reached at least 95% of the target.
    candidates = [result for result in results
                  if result.error is None and result.actual_sizes == {result.mode.size}
                  and result.measured_fps is not None and result.measured_fps >= .95 * result.mode.fps]
    if not candidates:
        return None

    # For interactive use, prefer higher requested FPS first. Then favor a
    # pixel count close to 720p and prefer default format negotiation on ties.
    return min(candidates, key=lambda result: (
        -result.mode.fps,
        abs(result.mode.size[0] * result.mode.size[1] - 1280 * 720),
        result.mode.fourcc is not None,
        -result.measured_fps,
    ))


def benchmark(args: argparse.Namespace) -> int:
    backends = (args.backend,) if args.backend else tuple(BACKENDS)
    sizes = (tuple(args.size),) if args.size else SIZES
    rates = (args.fps,) if args.fps else FRAME_RATES
    modes = [Mode(backend, fourcc, size, fps) for backend in backends
             for fourcc in (None, "MJPG") for size in sizes for fps in rates]

    print(f"OpenCV {cv2.__version__} | camera {args.camera} | {len(modes)} cases")
    print(f"Fresh open per case | {WARMUP_FRAMES} warm-up frames | {args.seconds:g} s target per sample")
    results = []
    for number, mode in enumerate(modes, start=1):
        if results:
            # Let the previous driver handle settle before asking the OS to
            # open the same hardware again. This wait is outside timing.
            sleep(.25)
        print(f"\n[{number}/{len(modes)}] {mode.backend.upper()} {mode.fourcc or 'DEFAULT'} "
              f"{mode.size[0]}x{mode.size[1]} @ {mode.fps} FPS")
        result = measure_mode(args.camera, mode, args.seconds)
        results.append(result)
        print_result(result)

    failed = sum(result.error is not None for result in results)
    print(f"\nCompleted {len(results) - failed}/{len(results)} samples; {failed} camera failures.")
    recommended = recommend_mode(results)
    if recommended is not None:
        print(f"Suggested starting mode: {recommended.mode}; {recommended.measured_fps:.2f} FPS measured.")
        print("Selection: exact frame size, near-target measured FPS, then nominal FPS and proximity to 720p.")
    else:
        print("No exact-size mode reached 95% of its target among completed samples.")

    # An expected dimensional fallback is valid measured evidence. A failed
    # open or read leaves an incomplete sample and makes the worker fail.
    return 1 if failed else 0


def log_worker(arguments: list[str]) -> int:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    path = LOG_DIR / datetime.now().strftime("benchmark_%Y%m%d_%H%M%S_%f.txt")

    # stderr goes to the same subprocess pipe as stdout. This records native
    # OpenCV warnings as well as Python print output in their observed order.
    command = [sys.executable, "-u", "-m", "Exercises.Chapter2.Solutions.Exercise4", "--worker", *arguments]
    environment = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    status = 1
    worker = None
    with path.open("w", encoding="utf-8", buffering=1) as log:
        try:
            log.write(f"Started: {datetime.now().isoformat(timespec='seconds')}\n")
            worker = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                      text=True, encoding="utf-8", errors="replace", env=environment)
            assert worker.stdout is not None  # Popen was asked to create a pipe.
            with worker.stdout:
                for line in worker.stdout:
                    log.write(line)
                    print(line, end="", flush=True)
            status = worker.wait()
        except KeyboardInterrupt:
            status = 130
            log.write("\nInterrupted from the parent process.\n")
        finally:
            if worker is not None and worker.poll() is None:
                worker.terminate()
                worker.wait()
            log.write(f"\nWorker exit code: {status}\n")
    print(f"Saved {path}")
    return status


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", choices=BACKENDS, help="limit the run to one backend")
    parser.add_argument("--size", nargs=2, metavar=("WIDTH", "HEIGHT"), type=int)
    parser.add_argument("--fps", choices=FRAME_RATES, type=int)
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--seconds", type=float, default=5.0, help="timed seconds per case")
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.camera < 0 or (args.size and min(args.size) <= 0) or not isfinite(args.seconds) or args.seconds <= 0:
        parser.error("use a nonnegative camera index and positive dimensions and sample duration")

    return benchmark(args) if args.worker else log_worker(sys.argv[1:])


if __name__ == "__main__":
    raise SystemExit(main())
