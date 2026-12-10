
from dataclasses import dataclass
import logging
from math import isfinite
from time import perf_counter_ns

import cv2
import numpy as np


logger = logging.getLogger(__name__)


class CameraError(RuntimeError):
    """An application-level error for failed camera operations."""


@dataclass(frozen=True)
class CameraConfiguration:
    """Requested settings. These can be constructed before a device exists."""

    camera_index: int = 0
    backend: int = cv2.CAP_DSHOW
    width: int = 1280
    height: int = 720
    target_fps: float = 60.0
    fourcc: str | None = None

    def __post_init__(self) -> None:
        # Fail before touching hardware if an input is intrinsically invalid.
        # A valid request can still be unsupported by a specific backend.
        if self.camera_index < 0 or self.width <= 0 or self.height <= 0:
            raise ValueError("Use a nonnegative camera index and positive dimensions.")
        if not isfinite(self.target_fps) or self.target_fps <= 0:
            raise ValueError("FPS must be finite and positive.")
        if self.fourcc is not None and (
            len(self.fourcc) != 4 or not self.fourcc.isascii() or not self.fourcc.isprintable()
        ):
            raise ValueError("FOURCC must consist of four printable ASCII characters.")


@dataclass(frozen=True)
class CameraSettings:
    """Settings reported by OpenCV after negotiation."""

    backend: str
    width: int
    height: int
    fps: float


@dataclass(frozen=True)
class CameraFrame:
    """One valid image, its sequence number, and application receipt time."""

    image: np.ndarray
    frame_index: int
    timestamp_ns: int


class CameraSubsystem:
    def __init__(self, configuration: CameraConfiguration) -> None:
        # Construction has no hardware side effects. An explicit open or
        # entering a with block starts the first acquisition session.
        self.configuration = configuration
        self._capture: cv2.VideoCapture | None = None
        self._frame_index = 0

    def open(self) -> None:
        if self._capture is not None:
            raise CameraError("This camera owner is already open.")

        capture = cv2.VideoCapture()
        try:
            config = self.configuration
            if not capture.open(config.camera_index, config.backend) or not capture.isOpened():
                raise CameraError(f"Could not open camera {config.camera_index}.")

            # Some formats constrain what resolutions or frame rates are
            # available. Apply an explicit format first, when supplied.
            if config.fourcc is not None:
                self._request(capture, cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*config.fourcc), "format")
            self._request(capture, cv2.CAP_PROP_FRAME_WIDTH, config.width, "width")
            self._request(capture, cv2.CAP_PROP_FRAME_HEIGHT, config.height, "height")
            self._request(capture, cv2.CAP_PROP_FPS, config.target_fps, "FPS")

            # Transfer ownership only after initialization finishes. If any
            # earlier operation raises, the local capture still needs release.
            self._frame_index = 0
            self._capture = capture
        except cv2.error as error:
            raise CameraError("OpenCV failed during camera initialization.") from error
        finally:
            if self._capture is None:
                capture.release()

    def isOpened(self) -> bool:
        return self._capture.isOpened()
        

    @staticmethod
    def _request(capture: cv2.VideoCapture, prop: int, value: float, name: str) -> None:
        # This subsystem accepts negotiated modes. A rejected request is
        # reported explicitly, and the caller can decide if a fallback fits.
        if not capture.set(prop, value):
            logger.warning("The camera rejected %s=%s", name, value)

    def _require_capture(self) -> cv2.VideoCapture:
        if self._capture is None or not self._capture.isOpened():
            raise CameraError("The camera is closed.")
        return self._capture

    def get_settings(self) -> CameraSettings:
        capture = self._require_capture()
        try:
            return CameraSettings(capture.getBackendName(),
                                  int(capture.get(cv2.CAP_PROP_FRAME_WIDTH)),
                                  int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                                  capture.get(cv2.CAP_PROP_FPS))
        except cv2.error as error:
            raise CameraError("Could not query the opened camera's settings.") from error

    def read(self) -> CameraFrame:
        capture = self._require_capture()
        try:
            ok, image = capture.read()
            # Record receipt immediately after read. Sensor exposure, USB
            # transfer, decoding, or queueing may have happened earlier.
            received_ns = perf_counter_ns()
        except cv2.error as error:
            raise CameraError("OpenCV failed during frame acquisition.") from error

        if not ok or image is None or image.size == 0:
            raise CameraError(f"No usable image at frame index {self._frame_index}.")

        frame = CameraFrame(image, self._frame_index, received_ns)
        self._frame_index += 1
        return frame

    def close(self) -> None:
        # Clear the reference first so repeated close calls are harmless.
        # A future open creates a fresh capture and restarts the frame index.
        capture = self._capture
        self._capture = None
        if capture is not None:
            capture.release()

    def __enter__(self) -> "CameraSubsystem":
        self.open()
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> bool:
        self.close()
        # False allows any application-side exception to keep propagating.
        return False
