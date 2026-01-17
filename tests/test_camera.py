"""Tests for gesture cursor system."""

from gesture_cursor.camera.camera_manager import CameraManager


def test_camera_manager_initialization() -> None:
    """Test camera manager initialization."""
    manager = CameraManager()
    # Note: This test assumes camera is available
    # In real scenario, mock the camera
    assert manager.camera_id == 0
