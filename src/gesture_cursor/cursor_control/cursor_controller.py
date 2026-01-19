"""Cursor control module."""

import logging
import time
from typing import Any, Dict, List

import pyautogui

from gesture_cursor.screen.screen_manager import ScreenManager
from gesture_cursor.utils.smoothing import CursorSmoother

logger = logging.getLogger(__name__)


class CursorController:
    """Controls the cursor based on gestures."""

    def __init__(self) -> None:
        pyautogui.FAILSAFE = False

        # Initialize screen manager
        self.screen_manager = ScreenManager()
        self.screen_manager.initialize()

        # Initialize cursor smoother with reasonable defaults
        # freq=30Hz (matches our frame rate), min_cutoff=2.0 (smooth but responsive), beta=0.5 (moderate adaptation)
        self.smoother = CursorSmoother(freq=30.0, min_cutoff=2.0, beta=0.5)

        # Click state management to prevent rapid clicking
        self.last_click_time = 0
        self.click_cooldown = 0.3  # 300ms cooldown between clicks

        # Relative motion tracking
        self.is_pointing = False
        self.last_finger_position = None  # (x_ratio, y_ratio) from previous frame
        self.initial_finger_position = None  # (x_ratio, y_ratio) when pointing started
        self.current_cursor_position = None  # (x, y) current cursor position

        logger.info(f"CursorController initialized. Screen size: {self.screen_manager.get_screen_size()}")

    def update_cursor(self, gestures: List[Dict[str, Any]]) -> None:
        """Update cursor position based on detected gestures."""
        if not gestures:
            logger.debug("No gestures to process")
            # Reset pointing state when no gestures detected
            self._reset_pointing_state()
            return

        gesture = gestures[0]  # Take first gesture
        logger.debug(f"Processing gesture: {gesture}")

        gesture_type = gesture.get("type", "unknown")
        position = gesture.get("position", (0.5, 0.5))
        current_time = time.time()

        if gesture_type == "point":
            self._handle_pointing_gesture(position, current_time)
        elif gesture_type in ["left_click", "right_click"]:
            self._handle_click_gesture(gesture_type, position, current_time)
        elif gesture_type == "fist":
            logger.debug("Fist gesture detected - no action")
            # Reset pointing state when fist is detected
            self._reset_pointing_state()
        elif gesture_type == "open_hand":
            logger.debug("Open hand gesture detected - could implement additional actions")
            # Reset pointing state for open hand too
            self._reset_pointing_state()
        else:
            logger.debug(f"Unknown gesture type: {gesture_type}")
            self._reset_pointing_state()

    def _handle_pointing_gesture(self, position: tuple, current_time: float) -> None:
        """Handle pointing gesture with relative motion control."""
        x_ratio, y_ratio = position

        # Get current cursor position if we don't have it
        if self.current_cursor_position is None:
            self.current_cursor_position = pyautogui.position()
            logger.debug(f"Initialized cursor position: {self.current_cursor_position}")

        if not self.is_pointing:
            # Just started pointing - initialize tracking
            self.is_pointing = True
            self.initial_finger_position = (x_ratio, y_ratio)
            self.last_finger_position = (x_ratio, y_ratio)
            logger.debug(f"Started pointing at finger position: {self.initial_finger_position}")
            return

        # Calculate finger movement delta from previous frame (not initial position)
        if self.last_finger_position is not None:
            last_x, last_y = self.last_finger_position
            delta_x = x_ratio - last_x
            delta_y = y_ratio - last_y

            # Apply smoothing to the frame-to-frame deltas
            smoothed_delta_x, smoothed_delta_y = self.smoother.smooth_position(delta_x, delta_y)

            # Convert deltas to screen space movement
            # Scale factor determines sensitivity - adjust as needed
            sensitivity = 1.0  # How much finger movement translates to cursor movement
            screen_width, screen_height = self.screen_manager.get_screen_size()

            cursor_delta_x = int(smoothed_delta_x * screen_width * sensitivity)
            cursor_delta_y = int(smoothed_delta_y * screen_height * sensitivity)

            # Calculate new cursor position
            current_x, current_y = self.current_cursor_position
            new_x = current_x + cursor_delta_x
            new_y = current_y + cursor_delta_y

            # Clamp to screen bounds
            screen_width, screen_height = self.screen_manager.get_screen_size()
            new_x = max(0, min(new_x, screen_width - 1))
            new_y = max(0, min(new_y, screen_height - 1))

            # Move cursor to new position
            pyautogui.moveTo(new_x, new_y)
            self.current_cursor_position = (new_x, new_y)

            logger.debug(f"Relative move: finger delta ({delta_x:.3f}, {delta_y:.3f}) -> cursor delta ({cursor_delta_x}, {cursor_delta_y}) -> position ({new_x}, {new_y})")

        self.last_finger_position = (x_ratio, y_ratio)

    def _handle_click_gesture(self, gesture_type: str, position: tuple, current_time: float) -> None:
        """Handle click gestures."""
        if current_time - self.last_click_time > self.click_cooldown:
            # Use current cursor position for click
            if self.current_cursor_position is None:
                self.current_cursor_position = pyautogui.position()

            x, y = self.current_cursor_position
            button = 'left' if gesture_type == 'left_click' else 'right'
            pyautogui.click(x, y, button=button)
            self.last_click_time = current_time
            logger.info(f"{gesture_type} at position: ({x}, {y})")

    def _reset_pointing_state(self) -> None:
        """Reset pointing state when gesture changes."""
        if self.is_pointing:
            logger.debug("Resetting pointing state")
        self.is_pointing = False
        self.last_finger_position = None
        self.initial_finger_position = None
        # Keep current_cursor_position to maintain continuity

    def reset_smoothing(self) -> None:
        """Reset the cursor smoothing filters."""
        self.smoother.reset()
        self._reset_pointing_state()
        logger.info("Cursor smoothing filters and pointing state reset")
