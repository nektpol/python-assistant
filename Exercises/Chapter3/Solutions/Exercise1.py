"""Exercise 3.1: verify BGR and RGB channel order with known pixels."""

import cv2
import numpy as np


PATCHES = (("Red", (0, 0, 255)), ("Green", (0, 255, 0)),
           ("Blue", (255, 0, 0)), ("Gray", (128, 128, 128)))
PATCH_SIZE = 100


def build_patches() -> np.ndarray:
    # Each patch has a known BGR color so the exercise can distinguish a
    # channel-order error from a change caused by camera white balance.
    image = np.empty((PATCH_SIZE, PATCH_SIZE * len(PATCHES), 3), dtype=np.uint8)
    for index, (_, bgr) in enumerate(PATCHES):
        left = index * PATCH_SIZE
        image[:, left:left + PATCH_SIZE] = bgr
    return image


def main() -> None:
    original = build_patches()

    # The conversion reorders bytes at each pixel. Neither the dtype nor the
    # number of rows, columns, or channels should change.
    rgb = cv2.cvtColor(original, cv2.COLOR_BGR2RGB)
    restored = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    print(f"BGR {original.shape}, {original.dtype} | RGB {rgb.shape}, {rgb.dtype} | "
          f"restored {restored.shape}, {restored.dtype}")
    for index, (name, _) in enumerate(PATCHES):
        y, x = PATCH_SIZE // 2, index * PATCH_SIZE + PATCH_SIZE // 2
        print(f"{name:5}: BGR {tuple(original[y, x].tolist())} -> RGB {tuple(rgb[y, x].tolist())}")
    print(f"Exact BGR round-trip: {np.array_equal(original, restored)}")
    print("The intentionally wrong preview swaps red and blue. Green and gray stay the same.")

    try:
        cv2.imshow("Correct - BGR data in a BGR preview", restored)

        # The window expects BGR. This deliberate mismatch is the comparison
        # the exercise asks for. Use the restored array for an ordinary preview.
        cv2.imshow("Intentional mismatch - RGB data in a BGR preview", rgb)
        cv2.waitKey(0)
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
