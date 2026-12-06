"""Exercise 6.3: inspect a preview point in source and normalized coordinates."""

import cv2

from Exercises.Chapter4.Solutions.Exercise1 import build_scene
from Exercises.Chapter4.Solutions.Exercise4 import Letterbox, letterbox
from .Exercise1 import containing_pixel


WINDOW = "Click to inspect coordinates - any key to close"


def report_click(fit: Letterbox, x: int, y: int) -> str:
    # HighGUI supplies pixel indices in the image displayed by this window.
    # Convert the clicked pixel center into the letterbox's edge coordinates.
    point = fit.to_source((x + .5, y + .5))
    if point is None:
        return f"Canvas ({x}, {y}): padding or outside the image."

    # The normalized point is still continuous. Convert it to an integer
    # pixel only when NumPy indexing is needed for sampling a color.
    u, v = point[0] / fit.source[0], point[1] / fit.source[1]
    source_x, source_y = containing_pixel(u, v, *fit.source)
    return (f"Canvas ({x}, {y}) -> source pixel ({source_x}, {source_y}); "
            f"normalized ({u:.4f}, {v:.4f}); NumPy index [{source_y}, {source_x}]")


def main() -> None:
    canvas, fit = letterbox(build_scene(), (480, 480))
    print(report_click(fit, 240, 240))
    print(report_click(fit, 120, 10))

    def on_mouse(event: int, x: int, y: int, _flags: int, _data: object) -> None:
        if event != cv2.EVENT_LBUTTONDOWN:
            return
        print(report_click(fit, x, y))

        # Paint into a new preview each time. The clean fitted image and its
        # geometry remain available to interpret additional clicks.
        marked = canvas.copy()
        cv2.circle(marked, (x, y), 5, (245, 245, 245), 1)
        cv2.imshow(WINDOW, marked)

    try:
        cv2.namedWindow(WINDOW, cv2.WINDOW_AUTOSIZE)
        cv2.imshow(WINDOW, canvas)
        cv2.setMouseCallback(WINDOW, on_mouse)
        cv2.waitKey(0)
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
