from __future__ import annotations

from datetime import datetime
from pathlib import Path
from time import perf_counter, sleep
import math
import os
import subprocess
import sys


# ============================================================
# Automatic logging (parent process)
# ============================================================

WORKER_FLAG = "--benchmark-worker"
LOG_DIRECTORY = Path(__file__).resolve().parent / "Logs"


def run_with_logging() -> int:
    """Run the benchmark in a child process and tee stdout/stderr to disk."""
    LOG_DIRECTORY.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    log_path = LOG_DIRECTORY / f"camera_benchmark_{timestamp}.txt"

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    command = [sys.executable, "-u", str(Path(__file__).resolve()), WORKER_FLAG]

    with log_path.open("w", encoding="utf-8", buffering=1) as log_file:
        def write_output(message: str) -> None:
            # Write to disk first so the log does not depend on console history.
            log_file.write(message)
            log_file.flush()
            print(message, end="", flush=True)

        write_output(f"Log file: {log_path}\n")
        write_output(f"Started: {datetime.now().isoformat(timespec='seconds')}\n\n")

        process = None
        exit_code = 1
        try:
            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                env=env,
            )
            assert process.stdout is not None
            with process.stdout:
                for line in process.stdout:
                    write_output(line)
            exit_code = process.wait()
        except KeyboardInterrupt:
            write_output("\n[LOGGER] Benchmark interrupted.\n")
            exit_code = 130
            if process is not None:
                if process.poll() is None:
                    process.terminate()
                process.wait()
        except OSError as error:
            write_output(f"\n[LOGGER ERROR] {error}\n")
            if process is not None and process.poll() is None:
                process.terminate()
                process.wait()
        finally:
            write_output(f"\nFinished: {datetime.now().isoformat(timespec='seconds')}\n")
            write_output(f"Worker exit code: {exit_code}\n")
            write_output(f"Log saved to: {log_path}\n")
    return exit_code


# ============================================================
# Benchmark (child process)
# ============================================================
# Import OpenCV in the child so its native diagnostics also enter the log.
# The parent does not need to initialize OpenCV at all.

if WORKER_FLAG in sys.argv:
    import cv2


CAMERA_INDEX = 0
BENCHMARK_DURATION = 5.0
WARMUP_FRAMES = 10
RELEASE_DELAY = 0.5

RESOLUTIONS = [
    (1920, 1080),
    (640, 360),
    (1280, 720),
    (640, 360),
    (960, 540),
    (640, 360),
]
TARGET_FPS = [30, 60]


def decode_fourcc(value: float) -> str:
    if not math.isfinite(value) or value <= 0:
        return "UNKNOWN"
    value = int(value) & 0xFFFFFFFF
    characters = [chr((value >> (8 * i)) & 0xFF) for i in range(4)]
    if not all(32 <= ord(c) <= 126 for c in characters):
        return f"0x{value:08X}"
    return "".join(characters)

def get_fourcc(cap: cv2.VideoCapture) -> str:
    return decode_fourcc(cap.get(cv2.CAP_PROP_FOURCC))

def get_camera_settings(cap: cv2.VideoCapture) -> dict:
    return {
        "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
        "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
        "fps": cap.get(cv2.CAP_PROP_FPS),
        "fourcc": get_fourcc(cap),
    }

def print_camera_settings(settings: dict) -> None:
    print(
        f"{settings['width']}x{settings['height']} "
        f"@ {settings['fps']:.2f} FPS | FOURCC: {settings['fourcc']}"
    )

def set_camera_property(cap: cv2.VideoCapture, property_id: int,
                        value: float, property_name: str) -> bool:
    try:
        success = cap.set(property_id, value)
        print(f"  SET {property_name:<12}: {value:<12} -> {success}")
        return success
    except cv2.error as error:
        print(f"  SET {property_name} FAILED: {error}")
        return False

def open_camera(camera_index: int, backend: int,
                requested_fourcc: str | None) -> cv2.VideoCapture | None:
    print("\nOpening camera...")
    cap = cv2.VideoCapture()
    start = perf_counter()
    keep = False
    try:
        success = cap.open(camera_index, backend)
        elapsed = perf_counter() - start
        if not success or not cap.isOpened():
            print("[ERROR] Could not open camera.")
            return None
        print(f"Backend: {cap.getBackendName()}")
        print(f"Initialization time: {elapsed:.3f}s")
        print("\nInitial camera settings:")
        print_camera_settings(get_camera_settings(cap))
        if requested_fourcc is not None:
            print(f"\nRequesting FOURCC: {requested_fourcc}")
            success = set_camera_property(
                cap, cv2.CAP_PROP_FOURCC,
                cv2.VideoWriter_fourcc(*requested_fourcc), "FOURCC"
            )
            print(f"FOURCC accepted: {success}")
            print(f"Reported FOURCC: {get_fourcc(cap)}")
        else:
            print("\nKeeping default FOURCC.")
        keep = True
        return cap
    except cv2.error as error:
        print(f"[ERROR] Camera initialization: {error}")
        return None
    finally:
        if not keep:
            cap.release()

def release_camera(cap: cv2.VideoCapture) -> None:
    start = perf_counter()
    cap.release()
    print(f"\nCamera released in {perf_counter() - start:.4f}s")
    sleep(RELEASE_DELAY)

def measure_capture(cap: cv2.VideoCapture) -> dict:
    result = {
        "frames": 0, "duration": 0.0, "measured_fps": 0.0,
        "average_read_ms": 0.0, "frame_sizes": set(), "error": None,
    }
    try:
        for _ in range(WARMUP_FRAMES):
            ret, frame = cap.read()
            if not ret or frame is None:
                result["error"] = "Warm-up frame failed."
                return result
    except cv2.error as error:
        result["error"] = f"Warm-up exception: {error}"
        return result

    total_read_time = 0.0
    start = perf_counter()
    try:
        while perf_counter() - start < BENCHMARK_DURATION:
            read_start = perf_counter()
            ret, frame = cap.read()
            read_end = perf_counter()
            if not ret or frame is None:
                result["error"] = "Frame acquisition failed."
                break
            total_read_time += read_end - read_start
            result["frames"] += 1
            height, width = frame.shape[:2]
            result["frame_sizes"].add((width, height))
    except cv2.error as error:
        result["error"] = str(error)

    elapsed = perf_counter() - start
    result["duration"] = elapsed
    if elapsed > 0:
        result["measured_fps"] = result["frames"] / elapsed
    if result["frames"] > 0:
        result["average_read_ms"] = total_read_time / result["frames"] * 1000
    return result

def test_configuration(cap: cv2.VideoCapture, requested_width: int,
                       requested_height: int, requested_fps: int) -> bool:
    print("\n" + "-" * 70)
    print(f"REQUESTED: {requested_width}x{requested_height} @ {requested_fps} FPS")
    print("\nBefore configuration:")
    before = get_camera_settings(cap)
    print_camera_settings(before)
    print("\nApplying properties:")
    width_success = set_camera_property(cap, cv2.CAP_PROP_FRAME_WIDTH, requested_width, "WIDTH")
    height_success = set_camera_property(cap, cv2.CAP_PROP_FRAME_HEIGHT, requested_height, "HEIGHT")
    fps_success = set_camera_property(cap, cv2.CAP_PROP_FPS, requested_fps, "FPS")
    all_properties_accepted = all([width_success, height_success, fps_success])
    print("\nAfter configuration:")
    reported = get_camera_settings(cap)
    print_camera_settings(reported)
    requested_resolution = (requested_width, requested_height)
    reported_resolution = (reported["width"], reported["height"])
    print(f"\nMeasuring capture for {BENCHMARK_DURATION:.1f} seconds...")
    result = measure_capture(cap)
    actual_sizes = result["frame_sizes"]
    print("\nRESULTS:")
    print(f"  All properties accepted : {all_properties_accepted}")
    print(f"  Reported resolution match: {requested_resolution == reported_resolution}")
    print(f"  Reported FPS match       : {math.isclose(requested_fps, reported['fps'], abs_tol=0.1)}")
    print(f"  Actual frame sizes       : {sorted(actual_sizes)}")
    print(f"  Actual matches requested : {actual_sizes == {requested_resolution}}")
    print(f"  Actual matches reported  : {actual_sizes == {reported_resolution}}")
    print(f"  Frames captured          : {result['frames']}")
    print(f"  Measurement duration     : {result['duration']:.3f}s")
    print(f"  Measured FPS             : {result['measured_fps']:.2f}")
    print(f"  Average read time        : {result['average_read_ms']:.3f}ms")
    print(f"  Reported FOURCC before   : {before['fourcc']}")
    print(f"  Reported FOURCC after    : {reported['fourcc']}")
    print(f"  Reported FOURCC final    : {get_fourcc(cap)}")
    if result["error"] is not None:
        print(f"\n[CAPTURE ERROR] {result['error']}")
        return False
    return result["frames"] > 0

def run_test(test_name: str, backend_name: str, backend: int,
             requested_fourcc: str | None) -> None:
    print("\n" + "=" * 70)
    print(f"TEST {test_name}")
    print(f"Backend: {backend_name}")
    print(f"FOURCC: {requested_fourcc or 'DEFAULT'}")
    print("=" * 70)
    cap = None
    try:
        for width, height in RESOLUTIONS:
            for fps in TARGET_FPS:
                if cap is None:
                    cap = open_camera(CAMERA_INDEX, backend, requested_fourcc)
                    if cap is None:
                        print("[ERROR] Test group aborted.")
                        return
                try:
                    success = test_configuration(cap, width, height, fps)
                except cv2.error as error:
                    print(f"[OPENCV EXCEPTION] {error}")
                    success = False
                if not success:
                    print("\n[RECOVERY] Releasing camera before the next configuration.")
                    release_camera(cap)
                    cap = None
    finally:
        if cap is not None:
            release_camera(cap)
    print(f"\nTEST {test_name} COMPLETED")

def benchmark_main() -> int:
    TESTS = [
        ("A", "DSHOW", cv2.CAP_DSHOW, None),
        ("B", "DSHOW", cv2.CAP_DSHOW, "MJPG"),
        ("C", "MSMF", cv2.CAP_MSMF, None),
        ("D", "MSMF", cv2.CAP_MSMF, "MJPG"),
    ]

    print("=" * 70)
    print("JARVIS - CAMERA BACKEND BENCHMARK")
    print("=" * 70)
    print(f"OpenCV version: {cv2.__version__}")
    print(f"Camera index: {CAMERA_INDEX}")
    print(f"Warm-up frames: {WARMUP_FRAMES}")
    print(f"Benchmark duration: {BENCHMARK_DURATION}s")
    try:
        for test in TESTS:
            run_test(*test)
    except KeyboardInterrupt:
        print("\n[BENCHMARK INTERRUPTED]")
        return 130
    print("\n" + "=" * 70)
    print("ALL BENCHMARK GROUPS FINISHED")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    if WORKER_FLAG in sys.argv:
        raise SystemExit(benchmark_main())
    raise SystemExit(run_with_logging())
