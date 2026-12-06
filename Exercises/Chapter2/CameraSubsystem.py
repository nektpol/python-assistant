import logging
import time

from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np


logger = logging.getLogger(__name__)


class CameraError(RuntimeError):
    """Represents an error related to the camera subsystem."""

    pass


@dataclass(frozen=True)
class CameraConfiguration:
    """
    Contains the requested camera configuration.

    This class does not open or communicate with the camera.
    It only describes how we want the camera to operate.
    """

    camera_index: int = 0
    backend: int = cv2.CAP_DSHOW

    width: int = 1920
    height: int = 1080
    target_fps: float = 30.0

    # None lets the backend negotiate the video format.
    # Alternatively, we could request "MJPG" or "YUY2".
    fourcc: Optional[str] = None

    def __post_init__(self):
        # Validate configuration immediately after construction.

        if self.camera_index < 0:
            raise ValueError("Camera index cannot be negative.")

        if self.width <= 0 or self.height <= 0:
            raise ValueError("Resolution must be positive.")

        if not np.isfinite(self.target_fps) or self.target_fps <= 0:
            raise ValueError("Target FPS must be finite and positive.")

        if self.fourcc is not None and (
            len(self.fourcc) != 4 or not self.fourcc.isascii()
        ):
            raise ValueError("FOURCC must contain exactly four ASCII characters.")


@dataclass(frozen=True)
class CameraSettings:
    """
    Contains the settings currently reported by the camera backend.

    Requested settings and reported settings are not necessarily
    identical because the device or backend may reject a request.
    """

    backend: str
    width: int
    height: int
    fps: float


@dataclass(frozen=True)
class CameraFrame:
    """
    Represents a single successfully acquired camera frame.

    The image contains the actual pixel data.
    The metadata describes when it was acquired by our application.
    """

    image: np.ndarray
    frame_index: int
    timestamp_ns: int


class CameraSubsystem:
    """
    Owns and manages an OpenCV VideoCapture resource.

    Responsibilities:
        - Camera initialization
        - Camera configuration
        - Frame acquisition
        - Application-side timestamps
        - Camera shutdown

    This class is intentionally independent of:
        - Preview windows
        - Image processing
        - Performance monitoring
        - Application-specific logic
    """

    def __init__(self, configuration: CameraConfiguration):

        self._configuration = configuration

        # No camera resource is acquired during construction.
        self._capture: Optional[cv2.VideoCapture] = None

        # Counts successfully acquired frames in the current session.
        self._frame_index = 0

    @property
    def configuration(self) -> CameraConfiguration:
        """Returns the requested camera configuration."""

        return self._configuration

    @property
    def is_open(self) -> bool:
        """Checks whether the camera resource is currently open."""

        return (
            self._capture is not None
            and self._capture.isOpened()
        )

    def open(self) -> None:
        """
        Initializes the physical camera and applies its configuration.

        Raises CameraError if initialization fails.
        """

        if self._capture is not None:
            raise CameraError("Camera has already been initialized.")

        # Create a local capture object first.
        # The subsystem will take ownership only after initialization
        # has completed successfully.
        capture = cv2.VideoCapture()

        initialized = False

        try:
            # Attempt to establish communication with the camera.
            success = capture.open(
                self._configuration.camera_index,
                self._configuration.backend
            )

            if not success or not capture.isOpened():
                raise CameraError(
                    f"Failed to open camera "
                    f"{self._configuration.camera_index}."
                )

            # Apply the requested resolution, FPS and video format.
            self._apply_configuration(capture)

            # Transfer ownership to the subsystem.
            self._capture = capture

            # Start a new acquisition session.
            self._frame_index = 0

            initialized = True

        except cv2.error as error:
            # Convert OpenCV-specific exceptions into errors that
            # belong to our application's camera subsystem.
            raise CameraError(
                "OpenCV failed to initialize the camera."
            ) from error

        finally:
            # If initialization failed at any stage, make sure the
            # partially initialized camera resource is released.
            if not initialized:
                capture.release()

    def _apply_configuration(
        self,
        capture: cv2.VideoCapture
    ) -> None:
        """
        Applies the requested settings to an opened camera.

        This is a private implementation detail and should not be
        called directly by the application.
        """

        config = self._configuration

        # Request the pixel format first, if explicitly configured.
        # Supported resolutions and FPS may depend on this format.
        if config.fourcc is not None:

            fourcc = cv2.VideoWriter_fourcc(*config.fourcc)

            self._set_property(
                capture,
                cv2.CAP_PROP_FOURCC,
                fourcc,
                "FOURCC"
            )

        self._set_property(
            capture,
            cv2.CAP_PROP_FRAME_WIDTH,
            config.width,
            "Width"
        )

        self._set_property(
            capture,
            cv2.CAP_PROP_FRAME_HEIGHT,
            config.height,
            "Height"
        )

        self._set_property(
            capture,
            cv2.CAP_PROP_FPS,
            config.target_fps,
            "FPS"
        )

    @staticmethod
    def _set_property(
        capture: cv2.VideoCapture,
        property_id: int,
        value: float,
        property_name: str
    ) -> None:
        """
        Requests a camera property change.

        A rejected property is logged as a warning rather than
        automatically terminating the application.
        """

        success = capture.set(property_id, value)

        if not success:
            logger.warning(
                "Camera rejected property %s = %s",
                property_name,
                value
            )

    def _require_capture(self) -> cv2.VideoCapture:
        """
        Returns a valid capture resource or raises an exception.

        Centralizes the validation used by operations that require
        an initialized camera.
        """

        capture = self._capture

        if capture is None or not capture.isOpened():
            raise CameraError("Camera is not open.")

        return capture

    def get_settings(self) -> CameraSettings:
        """
        Retrieves the actual settings reported by the backend.

        These values may differ from the requested configuration.
        """

        capture = self._require_capture()

        try:
            return CameraSettings(
                backend=capture.getBackendName(),

                width=int(
                    capture.get(cv2.CAP_PROP_FRAME_WIDTH)
                ),

                height=int(
                    capture.get(cv2.CAP_PROP_FRAME_HEIGHT)
                ),

                fps=capture.get(cv2.CAP_PROP_FPS)
            )

        except cv2.error as error:
            raise CameraError(
                "Failed to retrieve camera settings."
            ) from error

    def read(self) -> CameraFrame:
        """
        Acquires a single frame from the camera.

        Returns a CameraFrame containing:
            - Image data
            - Sequential frame index
            - Application-side acquisition timestamp

        Raises CameraError if frame acquisition fails.
        """

        capture = self._require_capture()

        try:
            success, image = capture.read()

            # Record the time immediately after acquisition returns.
            # This is NOT the physical sensor exposure timestamp.
            timestamp_ns = time.perf_counter_ns()

        except cv2.error as error:
            raise CameraError(
                "OpenCV failed during frame acquisition."
            ) from error

        # Never pass an invalid frame to the application.
        if not success or image is None or image.size == 0:
            raise CameraError(
                f"Failed to acquire frame {self._frame_index}."
            )

        frame = CameraFrame(
            image=image,
            frame_index=self._frame_index,
            timestamp_ns=timestamp_ns
        )

        self._frame_index += 1

        return frame

    def close(self) -> None:
        """
        Releases the underlying camera resource.

        This function is idempotent, meaning that calling it
        multiple times is safe.
        """

        capture = self._capture

        # Remove our reference before releasing the resource.
        self._capture = None

        if capture is not None:
            capture.release()

    def __enter__(self) -> "CameraSubsystem":
        """
        Executed automatically when entering a with statement.
        """

        self.open()

        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback
    ) -> bool:
        """
        Executed automatically when leaving a with statement,
        including when an exception occurs inside the block.
        """

        self.close()

        # False means that exceptions are not suppressed.
        # They continue propagating to the application.
        return False