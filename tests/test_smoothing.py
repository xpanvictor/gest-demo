"""Tests for cursor smoothing functionality."""

import pytest
from gesture_cursor.utils.smoothing import OneEuroFilter, CursorSmoother


def test_one_euro_filter_basic() -> None:
    """Test basic One Euro Filter functionality."""
    filter = OneEuroFilter(freq=30.0, min_cutoff=2.0, beta=0.5)

    # Test initial value
    result = filter.filter(0.5)
    assert result == 0.5

    # Test smoothing with multiple values
    result2 = filter.filter(0.6)
    assert result2 != 0.6  # Should be smoothed
    assert abs(result2 - 0.5) < abs(0.6 - 0.5)  # Should be closer to previous value


def test_cursor_smoother() -> None:
    """Test cursor smoother with X,Y coordinates."""
    smoother = CursorSmoother(freq=30.0, min_cutoff=2.0, beta=0.5)

    # Test initial position
    x, y = smoother.smooth_position(0.5, 0.5)
    assert x == 0.5
    assert y == 0.5

    # Test smoothing
    x2, y2 = smoother.smooth_position(0.6, 0.4)
    # Values should be smoothed (not exactly the input values)
    assert x2 != 0.6 or y2 != 0.4

    # Test reset
    smoother.reset()
    x3, y3 = smoother.smooth_position(0.7, 0.3)
    assert x3 == 0.7  # Should be reset to new value
    assert y3 == 0.3


def test_cursor_smoother_independence() -> None:
    """Test that X and Y coordinates are smoothed independently."""
    smoother = CursorSmoother()

    # Move X but keep Y constant
    x1, y1 = smoother.smooth_position(0.5, 0.5)
    x2, y2 = smoother.smooth_position(0.6, 0.5)  # Y unchanged

    assert x2 != x1  # X should change
    assert y2 == y1  # Y should remain the same