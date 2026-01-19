#!/usr/bin/env python3
"""Test script to demonstrate relative motion cursor control."""

import time
from unittest.mock import Mock, patch

from gesture_cursor.cursor_control.cursor_controller import CursorController


def test_relative_motion():
    """Test that cursor uses relative motion instead of absolute positioning."""
    print("Testing relative motion cursor control...")

    # Mock pyautogui to avoid actual cursor movement
    with patch('pyautogui.position') as mock_position, \
         patch('pyautogui.moveTo') as mock_move, \
         patch('gesture_cursor.screen.screen_manager.pyautogui.size') as mock_size:

        # Mock screen size
        mock_size.return_value = (1920, 1080)

        # Create controller
        controller = CursorController()

        # Mock initial cursor position
        mock_position.return_value = (960, 540)  # Center of screen

        print("1. Starting with fist (no movement)...")
        # Fist gesture - should not move cursor
        gestures = [{"type": "fist", "position": (0.5, 0.5)}]
        controller.update_cursor(gestures)
        assert not mock_move.called, "Cursor should not move with fist"
        print("   ✓ No cursor movement with fist")

        print("2. Switching to point gesture...")
        # Point gesture - should initialize but not move yet
        gestures = [{"type": "point", "position": (0.5, 0.5)}]
        controller.update_cursor(gestures)
        assert not mock_move.called, "Cursor should not move on first point frame"
        print("   ✓ Point gesture initialized, no movement yet")

        print("3. Moving finger right...")
        # Move finger to the right - should move cursor right
        gestures = [{"type": "point", "position": (0.6, 0.5)}]  # Finger moved right
        controller.update_cursor(gestures)
        assert mock_move.called, "Cursor should move when finger moves"
        # Check that cursor moved right from center (960) by some amount
        move_call = mock_move.call_args[0]
        new_x, new_y = move_call
        assert new_x > 960, f"Cursor should move right, got {new_x}"
        print(f"   ✓ Cursor moved right to ({new_x}, {new_y})")

        print("4. Switching back to fist...")
        # Reset move call tracking
        mock_move.reset_mock()
        # Fist gesture - should reset pointing state
        gestures = [{"type": "fist", "position": (0.6, 0.5)}]
        controller.update_cursor(gestures)
        print("   ✓ Pointing state reset")

        print("5. Pointing again from new finger position...")
        # Point again - should continue from current cursor position, not jump to finger
        gestures = [{"type": "point", "position": (0.7, 0.5)}]  # Finger at different position
        controller.update_cursor(gestures)
        # Should initialize pointing again without moving
        assert not mock_move.called, "Should not jump to new finger position"
        print("   ✓ No jump to new finger position")

        print("6. Moving finger from new reference point...")
        # Now move finger - should move relative to new reference
        gestures = [{"type": "point", "position": (0.8, 0.5)}]  # Finger moved further right
        controller.update_cursor(gestures)
        assert mock_move.called, "Cursor should move relative to new reference"
        move_call = mock_move.call_args[0]
        final_x, final_y = move_call
        assert final_x > new_x, f"Cursor should continue moving right, got {final_x} vs {new_x}"
        print(f"   ✓ Cursor continued moving right to ({final_x}, {final_y})")

        print("\n✅ All relative motion tests passed!")
        print("The cursor now uses relative motion control:")
        print("- Fist: No movement, resets pointing state")
        print("- Point: Tracks finger movement relative to start position")
        print("- No jumping when switching between gestures!")


if __name__ == "__main__":
    test_relative_motion()