"""Camera management module."""

import logging
from typing import Optional

import cv2
import numpy as np

logger = logging.getLogger(__name__)


class CameraManager:
    """Manages camera operations."""

    def __init__(self, camera_id: int = 0) -> None:
        self.camera_id = camera_id
        self.cap: Optional[cv2.VideoCapture] = None
        logger.info(f"CameraManager initialized with camera_id: {camera_id}")

    def initialize(self) -> None:
        """Initialize the camera."""
        logger.info(f"Attempting to open camera {self.camera_id}")
        self.cap = cv2.VideoCapture(self.camera_id)
        if not self.cap.isOpened():
            logger.error(f"Failed to open camera {self.camera_id}")
            raise RuntimeError(f"Cannot open camera {self.camera_id}")
        logger.info(f"Camera {self.camera_id} opened successfully")

    def capture_frame(self) -> Optional[np.ndarray]:
        """Capture a frame from the camera."""
        if self.cap is None:
            logger.warning("Camera not initialized")
            return None
        ret, frame = self.cap.read()
        if not ret:
            logger.warning("Failed to capture frame")
            return None
        logger.debug(f"Captured frame with shape: {frame.shape}")
        return frame

    def release(self) -> None:
        """Release the camera."""
        if self.cap:
            self.cap.release()
            logger.info("Camera released")
