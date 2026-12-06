"""Bonus: observe memory ownership, byte strides, and slicing side effects."""

import sys

import cv2
import numpy as np

from .Exercise1 import load_color


def describe(name: str, array: np.ndarray) -> None:
    # strides reports the byte step per axis. The blue view still advances
    # over the interleaved B, G, R bytes when moving one column to the right.
    print(f"{name}: shape={array.shape}, strides={array.strides}")
    print(f"  owns data={array.flags.owndata}, C-contiguous={array.flags.c_contiguous}")
    print(f"  nbytes={array.nbytes:,}, getsizeof={sys.getsizeof(array):,}")


def main() -> None:
    original = load_color()
    blue_view = original[:, :, 0]
    independent_blue = blue_view.copy()

    describe("A: original", original)
    describe("B: blue view", blue_view)
    describe("C: copied blue", independent_blue)
    print(f"A and B share bytes: {np.shares_memory(original, blue_view)}")
    print(f"B and C share bytes: {np.shares_memory(blue_view, independent_blue)}")

    # [:] changes the contents of the existing view. Reassigning blue_view to
    # a new array would only change which object the local name refers to.
    blue_view[:] = 0
    print(f"Nonzero blue values in A after edit: {np.count_nonzero(original[:, :, 0])}")
    print(f"Nonzero blue values still in C:      {np.count_nonzero(independent_blue)}")

    try:
        cv2.imshow("A - edited original", original)
        cv2.imshow("B - zeroed blue view", blue_view)
        cv2.imshow("C - unchanged copy", independent_blue)
        cv2.waitKey(0)
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
