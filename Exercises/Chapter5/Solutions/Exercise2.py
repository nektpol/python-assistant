"""Exercise 5.2: compare fixed, Otsu, and adaptive thresholding under uneven light."""

import cv2
import numpy as np

from Exercises.Chapter4.Solutions.Exercise2 import compare_images


def lit_target() -> tuple[np.ndarray, np.ndarray]:
    # Dark marks all have the same local contrast, but their absolute
    # intensities differ because the light increases from left to right.
    truth = np.zeros((136, 248), dtype=np.uint8)
    for x in (24, 64, 104, 144, 184, 224):
        truth[30:106, x - 4:x + 4] = 255
    light = np.broadcast_to(np.linspace(80, 225, truth.shape[1]), truth.shape)
    noise = np.random.default_rng(15).normal(0, 3, truth.shape)
    image = np.clip(light - 48 * (truth > 0) + noise, 0, 255).astype(np.uint8)
    return image, truth


def threshold_examples(image: np.ndarray) -> tuple[float, list[tuple[str, np.ndarray]]]:
    # INV makes dark pixels white, so all three masks use white foreground.
    _, fixed = cv2.threshold(image, 120, 255, cv2.THRESH_BINARY_INV)
    otsu_value, otsu = cv2.threshold(image, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)

    # Adaptive thresholding compares against a local mean minus C. The
    # neighborhood spans each mark and some nearby background on this target.
    adaptive = cv2.adaptiveThreshold(image, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                    cv2.THRESH_BINARY_INV, blockSize=31, C=14)
    return otsu_value, [("Fixed", fixed), ("Otsu", otsu), ("Adaptive", adaptive)]


def main() -> None:
    image, truth = lit_target()
    otsu_value, panels = threshold_examples(image)
    print(f"Fixed threshold: 120; Otsu selected: {otsu_value:.0f}")
    for label, mask in panels:
        selected, expected = mask > 0, truth > 0
        # IoU counts the overlapping white pixels over the white pixels in
        # either mask. It penalizes missed marks and accidental background.
        intersection = np.count_nonzero(selected & expected)
        union = np.count_nonzero(selected | expected)
        print(f"{label:8}: IoU {intersection / union:.3f}; false positives "
              f"{np.count_nonzero(selected & ~expected)}; misses {np.count_nonzero(expected & ~selected)}")
    try:
        cv2.imshow("Uneven lighting and three threshold methods", compare_images([("Input", image), ("Truth", truth), *panels]))
        cv2.waitKey(0)
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
