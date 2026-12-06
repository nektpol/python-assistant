from datetime import datetime
from pathlib import Path
import cv2


def inspect_and_configure_camera(camera_index: int = 0) -> None:
    cap = cv2.VideoCapture(camera_index)
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))

    if not cap.isOpened():
        cap.release()
        raise RuntimeError(f"Could not open camera at index {camera_index}")

    # Retrieve the active backend name
    backend_name = cap.getBackendName()
    print(f"Active Backend: {backend_name}")

    # Print reported camera resolution and FPS (initial defaults)
    default_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    default_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    default_fps = cap.get(cv2.CAP_PROP_FPS)
    print(f"Default Reported Settings: {default_w}x{default_h} @ {default_fps:.2f} FPS\n")

    # Target test matrix
    resolutions = [(1920,1080),(640,360),(1280,720),(640,360),(960,540),(640,360)]
    target_fps_list = [30, 60]

    # Record the requested and reported values
    results: list[dict] = []

    try:
        # Request 640x480, 1280x720, and 1920x1080 resolutions
        # Request 30 FPS and 60 FPS at each resolution
        for req_w, req_h in resolutions:
            for req_fps in target_fps_list:
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, req_w)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, req_h)
                cap.set(cv2.CAP_PROP_FPS, req_fps)

                # Read back what the driver/backend actually accepted
                rep_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                rep_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                rep_fps = cap.get(cv2.CAP_PROP_FPS)

                # [x] Verify the reported resolution against the actual frame shape
                ret, frame = cap.read()
                if ret and frame is not None:
                    actual_h, actual_w = frame.shape[:2]
                    shape_matches = (actual_w == rep_w) and (actual_h == rep_h)
                else:
                    actual_w, actual_h = 0, 0
                    shape_matches = False

                record = {
                    "requested": f"{req_w}x{req_h} @ {req_fps}fps",
                    "reported": f"{rep_w}x{rep_h} @ {rep_fps:.1f}fps",
                    "actual_frame": f"{actual_w}x{actual_h}",
                    "verified": shape_matches,
                }
                results.append(record)

        # Print formatted summary table of recorded results
        print(f"{'REQUESTED':<22} | {'REPORTED BY DRIVER':<24} | {'ACTUAL FRAME':<14} | {'MATCH'}")
        print("-" * 76)
        for r in results:
            print(
                f"{r['requested']:<22} | {r['reported']:<24} | "
                f"{r['actual_frame']:<14} | {r['verified']}"
            )

        # Reset to a comfortable preview resolution (e.g., 1280x720 @ 30 FPS)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        cap.set(cv2.CAP_PROP_FPS, 30)

        # [x] Save a snapshot when S is pressed using a portable export path
        export_dir = Path.home() / "Pictures" / "opencv_snapshots"
        export_dir.mkdir(parents=True, exist_ok=True)

        print(f"\nLive preview started. Press 'S' to save snapshot to {export_dir}, or 'Q'/'Esc' to quit.")
        while True:
            ret, frame = cap.read()
            if not ret or frame is None:
                print("[WARNING] Frame grab failed.")
                break

            cv2.imshow("Camera Configuration Preview", frame)
            key = cv2.waitKey(1) & 0xFF

            if key in (ord("s"), ord("S")):
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                file_path = export_dir / f"snapshot_{timestamp}.png"
                # cv2.imwrite expects a string path
                if cv2.imwrite(str(file_path), frame):
                    print(f"[SAVED] Snapshot written to: {file_path}")
                else:
                    print(f"[ERROR] Failed to write snapshot to: {file_path}")

            elif key in (ord("q"), ord("Q"), 27):
                break

    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    inspect_and_configure_camera(0)
