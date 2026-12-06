"""Exercise 1.1: load an image and inspect its array representation."""

from pathlib import Path
import sys

import cv2
import numpy as np


# Resolve from this file so launching from a different working directory still
# finds the same course asset. parents[2] is Exercises/ in this package layout.
IMAGE_PATH = Path(__file__).resolve().parents[2] / "Assets" / "JarvisImage.jpg"


def load_color(path: Path = IMAGE_PATH) -> np.ndarray:
    # IMREAD_COLOR asks for the ordinary 8-bit, three-channel BGR decode. The
    # return value can still be None when the file is absent or unreadable.
    image = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if image is None or image.size == 0:
        raise ValueError(f"Could not decode a color image from {path}")
    return image


def main() -> None:
    image = load_color()

    # NumPy indexes a row before a column, so shape starts with height and
    # width. Descriptions of resolution usually write width × height.
    height, width, channels = image.shape
    bytes_per_channel = image.itemsize
    calculated_bytes = height * width * channels * bytes_per_channel

    print(f"Resolution: {width} x {height}")
    print(f"Shape: {image.shape}; dtype: {image.dtype}; channels: {channels}")
    print(f"Calculated size: {calculated_bytes:,} bytes")
    print(f"Array nbytes:     {image.nbytes:,} bytes ({image.nbytes / 1024**2:.2f} MiB)")

    # nbytes counts the bytes represented by the elements. getsizeof reports
    # how Python accounts for the object and can differ for an owning array and
    # a view. A JPEG's file length is a different number because it is encoded.
    print(f"Python object size: {sys.getsizeof(image):,} bytes")
    print(f"Encoded file size:  {IMAGE_PATH.stat().st_size:,} bytes")
    if calculated_bytes != image.nbytes:
        raise AssertionError("The size calculation disagrees with the decoded array.")

    # waitKey gives HighGUI time to paint the image. A value of 0 keeps this
    # still-image preview open until the user presses a key.
    try:
        cv2.imshow("Chapter 1 - image inspection", image)
        cv2.waitKey(0)
    finally:
        cv2.destroyAllWindows()


# Importing load_color from another exercise leaves the preview closed.
if __name__ == "__main__":
    main()
