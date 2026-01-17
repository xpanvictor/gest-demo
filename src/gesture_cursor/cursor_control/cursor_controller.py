"""Cursor control module."""

import logging
from typing import Any, Dict, List

import pyautogui

from gesture_cursor.utils.smoothing import CursorSmoother

logger = logging.getLogger(__name__)


class CursorController:
    """Controls the cursor based on gestures."""

    def __init__(self) -> None:
        pyautogui.FAILSAFE = False
        self.screen_width, self.screen_height = pyautogui.size()
        # Initialize cursor smoother with reasonable defaults
        # freq=30Hz (matches our frame rate), min_cutoff=2.0 (smooth but responsive), beta=0.5 (moderate adaptation)
        self.smoother = CursorSmoother(freq=30.0, min_cutoff=2.0, beta=0.5)
        logger.info(f"CursorController initialized. Screen size: {self.screen_width}x{self.screen_height}")

    def update_cursor(self, gestures: List[Dict[str, Any]]) -> None:
        """Update cursor position based on detected gestures."""
        if not gestures:
            logger.debug("No gestures to process")
            return

        gesture = gestures[0]  # Take first gesture
        logger.debug(f"Processing gesture: {gesture}")

        gesture_type = gesture.get("type", "unknown")
        position = gesture.get("position", (0.5, 0.5))

        if gesture_type in ["point", "open_hand"]:
            x_ratio, y_ratio = position

            # Apply smoothing to the cursor position
            smoothed_x, smoothed_y = self.smoother.smooth_position(x_ratio, y_ratio)

            # Convert to screen coordinates
            x = int(smoothed_x * self.screen_width)
            y = int(smoothed_y * self.screen_height)
            logger.debug(f"Moving cursor to smoothed position: ({x}, {y}) from raw ({x_ratio:.3f}, {y_ratio:.3f})")
            pyautogui.moveTo(x, y)
        elif gesture_type == "fist":
            logger.debug("Fist gesture detected - could implement drag or click")
            # For now, just log
        else:
            logger.debug(f"Unknown gesture type: {gesture_type}")

    def reset_smoothing(self) -> None:
        """Reset the cursor smoothing filters."""
        self.smoother.reset()
        logger.info("Cursor smoothing filters reset")
