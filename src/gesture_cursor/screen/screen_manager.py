"""Screen management module for coordinate mapping and initialization."""

import logging
from typing import Tuple

import pyautogui

logger = logging.getLogger(__name__)


class ScreenManager:
    """Manages screen size and coordinate mapping."""

    def __init__(self) -> None:
        self.screen_width: int = 0
        self.screen_height: int = 0
        self.initialized: bool = False

    def initialize(self) -> None:
        """Initialize screen manager and get screen dimensions."""
        try:
            self.screen_width, self.screen_height = pyautogui.size()
            self.initialized = True
            logger.info(f"Screen initialized: {self.screen_width}x{self.screen_height}")
        except Exception as e:
            logger.error(f"Failed to initialize screen: {e}")
            raise

    def get_screen_size(self) -> Tuple[int, int]:
        """Get the screen dimensions."""
        if not self.initialized:
            raise RuntimeError("ScreenManager not initialized")
        return self.screen_width, self.screen_height

    def map_to_screen_coordinates(self, x_ratio: float, y_ratio: float) -> Tuple[int, int]:
        """
        Map normalized coordinates (0-1) to screen coordinates.

        Args:
            x_ratio: X coordinate as ratio (0=left, 1=right)
            y_ratio: Y coordinate as ratio (0=top, 1=bottom)

        Returns:
            Screen coordinates (x, y)
        """
        if not self.initialized:
            raise RuntimeError("ScreenManager not initialized")

        # Clamp ratios to valid range
        x_ratio = max(0.0, min(1.0, x_ratio))
        y_ratio = max(0.0, min(1.0, y_ratio))

        # Map to screen coordinates (ensure within valid bounds)
        x = int(x_ratio * (self.screen_width - 1))
        y = int(y_ratio * (self.screen_height - 1))

        return x, y

    def validate_mapping(self) -> bool:
        """Validate that screen mapping is working correctly."""
        if not self.initialized:
            return False

        # Test mapping corners
        corners = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1.0, 1.0)]
        for x_ratio, y_ratio in corners:
            x, y = self.map_to_screen_coordinates(x_ratio, y_ratio)
            if not (0 <= x < self.screen_width and 0 <= y < self.screen_height):
                logger.error(f"Invalid mapping: ({x_ratio}, {y_ratio}) -> ({x}, {y})")
                return False

        logger.info("Screen mapping validation passed")
        return True