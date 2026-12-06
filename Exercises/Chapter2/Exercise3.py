import cv2
import time
from collections import deque


def main():

    # ---------------------------------------------
    # Configuration
    # ---------------------------------------------

    CAMERA_INDEX = 0
    HISTORY_SIZE = 120
    WINDOW_NAME = "JARVIS - Performance Monitor"

    # Artificial processing delay in milliseconds.
    processing_delay_ms = 0

    # ---------------------------------------------
    # Performance measurement variables
    # ---------------------------------------------

    # A bounded collection of recent frame durations.
    #
    # When the collection reaches 120 elements,
    # adding a new element automatically removes
    # the oldest element.
    frame_history = deque(maxlen=HISTORY_SIZE)

    # Used to measure the duration of a complete
    # iteration, from one loop start to the next.
    previous_loop_start = None

    frame_time = 0.0
    instantaneous_fps = 0.0
    average_fps = 0.0

    min_frame_time = 0.0
    max_frame_time = 0.0
    avg_frame_time = 0.0

    # Durations of the individual execution stages.
    acquisition_time = 0.0
    processing_time = 0.0
    display_time = 0.0
    overhead_time = 0.0

    # ---------------------------------------------
    # Camera initialization
    # ---------------------------------------------

    cap = cv2.VideoCapture(CAMERA_INDEX)

    try:

        if not cap.isOpened():
            raise RuntimeError("Failed to open camera.")

        print(f"Active backend: {cap.getBackendName()}")
        print(f"Reported FPS: {cap.get(cv2.CAP_PROP_FPS)}")

        cv2.namedWindow(WINDOW_NAME)

        while True:

            # =====================================
            # 1. MEASURE COMPLETE LOOP DURATION
            # =====================================

            loop_start = time.perf_counter()

            # We can only measure a completed iteration
            # after the next iteration has started.
            #
            # The first iteration therefore has no
            # available performance measurements.

            if previous_loop_start is not None:

                frame_time = loop_start - previous_loop_start

                # Instantaneous FPS is the theoretical
                # throughput based on the last iteration.
                instantaneous_fps = 1.0 / frame_time

                # Store the completed frame duration.
                frame_history.append(frame_time)

                # Calculate statistics using all the
                # durations currently stored in history.
                total_time = sum(frame_history)

                min_frame_time = min(frame_history)
                max_frame_time = max(frame_history)

                avg_frame_time = (
                    total_time / len(frame_history)
                )

                # Average FPS is the number of frames
                # divided by their total elapsed time.
                average_fps = (
                    len(frame_history) / total_time
                )

                # Time not directly attributed to one
                # of the three measured execution stages.
                overhead_time = max(
                    0.0,
                    frame_time
                    - acquisition_time
                    - processing_time
                    - display_time
                )

            previous_loop_start = loop_start

            # =====================================
            # 2. ACQUISITION
            # =====================================

            acquisition_start = time.perf_counter()

            success, frame = cap.read()

            acquisition_end = time.perf_counter()

            if not success:
                print("Failed to acquire camera frame.")
                break

            # =====================================
            # 3. PROCESSING
            # =====================================

            processing_start = time.perf_counter()

            # Simulate expensive processing.
            #
            # sleep() accepts seconds, so we divide
            # milliseconds by 1000.
            #
            # This introduces latency without performing
            # actual CPU-intensive calculations.

            if processing_delay_ms > 0:
                time.sleep(processing_delay_ms / 1000.0)

            # -------------------------------------
            # Construct the performance overlay
            # -------------------------------------

            # All performance durations are stored
            # internally in seconds.
            #
            # We multiply by 1000 for display in ms.
            #
            # The measurements represent the previous
            # completed iteration, not the current one.

            lines = [
                "J.A.R.V.I.S. - Performance Monitor",
                "",
                f"Instant FPS: {instantaneous_fps:.2f}",
                f"Average FPS: {average_fps:.2f}",
                "",
                f"Frame Time: {frame_time * 1000:.2f} ms",
                f"Min Frame: {min_frame_time * 1000:.2f} ms",
                f"Max Frame: {max_frame_time * 1000:.2f} ms",
                f"Avg Frame: {avg_frame_time * 1000:.2f} ms",
                "",
                f"Acquisition: {acquisition_time * 1000:.2f} ms",
                f"Processing: {processing_time * 1000:.2f} ms",
                f"Display/Events: {display_time * 1000:.2f} ms",
                f"Overhead: {overhead_time * 1000:.2f} ms",
                "",
                f"Target Delay: {processing_delay_ms} ms",
                f"History: {len(frame_history)}/{HISTORY_SIZE}",
                "",
                "[0] No delay   [1] 10 ms",
                "[2] 30 ms      [3] 60 ms",
                "[Q] Quit"
            ]

            # Draw a dark background to make the
            # information readable regardless of
            # what the camera is looking at.

            cv2.rectangle(
                frame,
                (5, 5),
                (410, 20 + len(lines) * 22),
                (0, 0, 0),
                thickness=-1
            )

            # Draw each line at a different vertical
            # position on the camera frame.

            for index, line in enumerate(lines):

                cv2.putText(
                    frame,
                    line,
                    (15, 25 + index * 22),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 0),
                    1,
                    cv2.LINE_AA
                )

            processing_end = time.perf_counter()

            # =====================================
            # 4. DISPLAY AND EVENT HANDLING
            # =====================================

            display_start = time.perf_counter()

            cv2.imshow(WINDOW_NAME, frame)

            # waitKey processes GUI events and allows
            # OpenCV's window to remain responsive.
            #
            # The argument is a minimum requested
            # waiting duration, not a precise timer.

            key = cv2.waitKey(1) & 0xFF

            display_end = time.perf_counter()

            # =====================================
            # 5. STORE INDIVIDUAL STAGE DURATIONS
            # =====================================

            # These measurements will be displayed
            # during the next iteration.

            acquisition_time = (
                acquisition_end - acquisition_start
            )

            processing_time = (
                processing_end - processing_start
            )

            display_time = (
                display_end - display_start
            )

            # =====================================
            # 6. HANDLE USER INPUT
            # =====================================

            if key == ord("q"):
                break

            elif key == ord("0"):
                processing_delay_ms = 0

            elif key == ord("1"):
                processing_delay_ms = 10

            elif key == ord("2"):
                processing_delay_ms = 30

            elif key == ord("3"):
                processing_delay_ms = 60

    finally:

        # Guaranteed resource cleanup, even if an
        # exception occurs during execution.

        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()