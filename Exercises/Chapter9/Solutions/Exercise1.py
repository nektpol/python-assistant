"""Exercise 9.1: compare normalized image values and pixel distances."""

from math import hypot

from Exercises.Chapter8.Solutions.Exercise1 import LANDMARK_XY


def to_image_xy(point: tuple[float, float], size: tuple[int, int]) -> tuple[float, float]:
    # Keep subpixel precision in edge coordinates. x and y normalize by
    # different dimensions, so normalized deltas need not measure equal distances.
    return point[0] * size[0], point[1] * size[1]


def main() -> None:
    frame_size = 1280, 720
    first, second = LANDMARK_XY[4], LANDMARK_XY[8]
    ax, ay = to_image_xy(first, frame_size)
    bx, by = to_image_xy(second, frame_size)
    print(f"Thumb {first} -> ({ax:.2f}, {ay:.2f}) pixels")
    print(f"Index {second} -> ({bx:.2f}, {by:.2f}) pixels")
    print(f"Thumb-to-index distance in the image plane: {hypot(bx - ax, by - ay):.2f} px")
    print(f"The same normalized delta .1 is {frame_size[0] / 10:g} px across and {frame_size[1] / 10:g} px down.")


if __name__ == "__main__":
    main()
