"""Exercise 4.2: compare interpolation and resize with or without distortion."""

import cv2
import numpy as np

from .Exercise1 import build_scene


def fit_size(source: tuple[int, int], target: tuple[int, int]) -> tuple[int, int]:
    source_width, source_height = source
    target_width, target_height = target
    if min(source_width, source_height, target_width, target_height) <= 0:
        raise ValueError("Source and target dimensions must be positive.")

    # The smaller of the two ratios is the scale that fits on both axes.
    # Use integer pixel dimensions, rounding positive halves up. Clamp once
    # so even an extremely narrow fitted image retains at least one pixel.
    scale = min(target_width / source_width, target_height / source_height)
    width = max(1, min(target_width, int(source_width * scale + .5)))
    height = max(1, min(target_height, int(source_height * scale + .5)))
    return width, height


def checkerboard(width: int = 280, height: int = 196, cell: int = 7) -> np.ndarray:
    # Build row and column vectors. Integer division gets the square index
    # along each axis and the parity of their sum selects black or white.
    rows, columns = np.ogrid[:height, :width]
    return ((rows // cell + columns // cell) % 2 * 255).astype(np.uint8)


def compare_images(images: list[tuple[str, np.ndarray]]) -> np.ndarray:
    # Give each image a title strip outside its data. Decorating the actual
    # samples would change the pixels we are trying to compare.
    panels = []
    for label, image in images:
        panel = cv2.copyMakeBorder(image, 26, 0, 0, 0, cv2.BORDER_CONSTANT, value=32)
        cv2.putText(panel, label, (5, 17), cv2.FONT_HERSHEY_SIMPLEX, .43, 230, 1, cv2.LINE_AA)
        panels.append(panel)
    return np.hstack(panels)


def main() -> None:
    source = checkerboard()
    down_size = (91, 64)
    methods = [("Nearest", cv2.INTER_NEAREST), ("Linear", cv2.INTER_LINEAR), ("Area", cv2.INTER_AREA)]

    # Keep the source and destination size constant so the kernel is the
    # only cause of differences. dsize uses (width, height) in OpenCV.
    reduced = [(label, cv2.resize(source, down_size, interpolation=method)) for label, method in methods]
    for label, image in reduced:
        # A nearest-neighbor result can only copy 0 or 255 in this example.
        # Intermediate values in the other results reflect blended samples.
        mixed = np.count_nonzero((image > 0) & (image < 255))
        print(f"{label:7} {image.shape[1]} x {image.shape[0]}: {mixed:,} intermediate gray pixels")

    # Enlarge one common thumbnail with different methods. Using a different
    # thumbnail per method would mix up information lost in the earlier step.
    thumbnail = reduced[0][1]
    up_size = (down_size[0] * 2, down_size[1] * 2)
    enlarged = [(label, cv2.resize(thumbnail, up_size, interpolation=method)) for label, method in methods[:2]]

    # The scene contains circles. An intentionally wide canvas makes their
    # distortion apparent when x and y scale by different amounts.
    scene = build_scene()
    source_size = (scene.shape[1], scene.shape[0])
    target = (480, 240)
    fitted_size = fit_size(source_size, target)
    stretched = cv2.resize(scene, target, interpolation=cv2.INTER_LINEAR)
    fitted = cv2.resize(scene, fitted_size, interpolation=cv2.INTER_LINEAR)
    print(f"Source {source_size} -> stretched {target} with scales 1.50 and 1.00")
    print(f"Same bounds -> fitted {fitted_size}, circle proportions preserved")

    try:
        cv2.imshow("Downsampling comparison", compare_images(reduced))
        cv2.imshow("Same thumbnail enlarged two ways", compare_images(enlarged))
        cv2.imshow("Stretched into 480x240", stretched)
        cv2.imshow("Aspect-preserving fit", fitted)
        cv2.waitKey(0)
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
