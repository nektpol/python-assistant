"""Exercise 1.4: inspect, reconstruct, and reorder image channels."""

import cv2
import numpy as np

from .Exercise1 import load_color


def main() -> None:
    bgr = load_color()

    # Selecting one channel yields a two-dimensional view. For example,
    # a bright pixel in the blue plane has a large blue component in bgr.
    # Avoid editing these views while the original is still needed.
    blue, green, red = (bgr[:, :, index] for index in range(3))

    # Stack along the final axis to turn three H × W planes back into one
    # H × W × 3 array. The exact equality check includes every pixel.
    reconstructed = np.stack((blue, green, red), axis=-1)
    if not np.array_equal(reconstructed, bgr):
        raise AssertionError("Reconstruction changed pixel values.")
    print("Reconstructed pixels match exactly.")

    # These bytes are in RGB order. Passing them to a BGR preview is deliberate
    # here, so the preview shows the characteristic red/blue swap.
    swapped = np.stack((red, green, blue), axis=-1)
    y, x = np.unravel_index(np.argmax(np.abs(red.astype(int) - blue)), red.shape)
    print(f"Pixel ({x}, {y}): BGR {bgr[y, x]} and swapped {swapped[y, x]}")
    print(f"Channel planes share memory: {np.shares_memory(bgr, blue)}")

    # A one-channel plane is rendered as gray; imshow does not apply the
    # original plane's blue, green, or red color to its intensity values.
    try:
        for label, image in [("Blue plane", blue), ("Green plane", green), ("Red plane", red),
                             ("Reconstructed BGR", reconstructed), ("RGB displayed as BGR", swapped)]:
            cv2.imshow(label, image)
        cv2.waitKey(0)
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
