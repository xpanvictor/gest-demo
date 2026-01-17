"""One Euro Filter implementation for smoothing cursor movement."""

import math
import time
from typing import Optional, Tuple


class LowPassFilter:
    """Low-pass filter for smoothing values."""

    def __init__(self, alpha: float) -> None:
        self.alpha = alpha
        self.y: Optional[float] = None
        self.s: Optional[float] = None

    def filter(self, value: float, timestamp: Optional[float] = None) -> float:
        """Apply low-pass filter to the value."""
        if self.y is None:
            self.y = value
            if timestamp is not None:
                self.s = value
        elif timestamp is not None and self.s is not None:
            self.s = self.alpha * value + (1 - self.alpha) * self.s
            self.y = self.s
        else:
            self.y = self.alpha * value + (1 - self.alpha) * self.y

        return self.y


class OneEuroFilter:
    """One Euro Filter for smoothing noisy signals with micro-movements."""

    def __init__(self, freq: float = 30.0, min_cutoff: float = 1.0, beta: float = 0.0,
                 d_cutoff: float = 1.0) -> None:
        """
        Initialize One Euro Filter.

        Args:
            freq: Frequency of incoming values (Hz)
            min_cutoff: Minimum cutoff frequency
            beta: Cutoff slope
            d_cutoff: Cutoff frequency for derivative
        """
        self.freq = freq
        self.min_cutoff = min_cutoff
        self.beta = beta
        self.d_cutoff = d_cutoff

        # Filters for value and derivative
        self.x_filter = LowPassFilter(self._alpha(self.min_cutoff))
        self.dx_filter = LowPassFilter(self._alpha(self.d_cutoff))

        # Previous values for derivative calculation
        self.prev_value: Optional[float] = None
        self.prev_timestamp: Optional[float] = None

    def _alpha(self, cutoff: float) -> float:
        """Calculate alpha value for given cutoff frequency."""
        tau = 1.0 / (2 * math.pi * cutoff)
        te = 1.0 / self.freq
        return 1.0 / (1.0 + tau / te)

    def filter(self, value: float, timestamp: Optional[float] = None) -> float:
        """
        Apply One Euro Filter to smooth the value.

        Args:
            value: Current value to filter
            timestamp: Optional timestamp for derivative calculation

        Returns:
            Smoothed value
        """
        if timestamp is None:
            timestamp = time.time()

        # Calculate derivative if we have previous values
        if self.prev_value is not None and self.prev_timestamp is not None:
            dx = (value - self.prev_value) / (timestamp - self.prev_timestamp)
            edx = self.dx_filter.filter(dx, timestamp)

            # Calculate adaptive cutoff frequency
            cutoff = self.min_cutoff + self.beta * abs(edx)
            self.x_filter.alpha = self._alpha(cutoff)
        else:
            # First value, use minimum cutoff
            self.x_filter.alpha = self._alpha(self.min_cutoff)

        # Apply filter
        filtered_value = self.x_filter.filter(value, timestamp)

        # Update previous values
        self.prev_value = value
        self.prev_timestamp = timestamp

        return filtered_value


class CursorSmoother:
    """Smooths cursor movement using One Euro Filters for X and Y coordinates."""

    def __init__(self, freq: float = 30.0, min_cutoff: float = 2.0, beta: float = 0.5) -> None:
        """
        Initialize cursor smoother.

        Args:
            freq: Frequency of cursor updates (Hz)
            min_cutoff: Minimum cutoff frequency for smoothing
            beta: Cutoff slope for adaptive filtering
        """
        self.x_filter = OneEuroFilter(freq=freq, min_cutoff=min_cutoff, beta=beta)
        self.y_filter = OneEuroFilter(freq=freq, min_cutoff=min_cutoff, beta=beta)

    def smooth_position(self, x: float, y: float, timestamp: Optional[float] = None) -> Tuple[float, float]:
        """
        Smooth cursor position using One Euro Filters.

        Args:
            x: X coordinate (0-1 normalized)
            y: Y coordinate (0-1 normalized)
            timestamp: Optional timestamp

        Returns:
            Smoothed (x, y) coordinates
        """
        smoothed_x = self.x_filter.filter(x, timestamp)
        smoothed_y = self.y_filter.filter(y, timestamp)
        return smoothed_x, smoothed_y

    def reset(self) -> None:
        """Reset the filters (useful when switching gestures or starting new tracking)."""
        self.x_filter = OneEuroFilter(freq=self.x_filter.freq,
                                    min_cutoff=self.x_filter.min_cutoff,
                                    beta=self.x_filter.beta)
        self.y_filter = OneEuroFilter(freq=self.y_filter.freq,
                                    min_cutoff=self.y_filter.min_cutoff,
                                    beta=self.y_filter.beta)
