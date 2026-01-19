#!/usr/bin/env python3
"""Demo script showing different coordinate mapping configurations."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from gesture_cursor.gesture_recognition.gesture_detector import GestureDetector

def demo_coordinate_mapping():
    """Demonstrate different coordinate mapping configurations."""
    detector = GestureDetector()

    print("=== Coordinate Mapping Demo ===\n")

    # Test positions
    test_positions = [
        (0.0, 0.0),  # Top-left
        (1.0, 0.0),  # Top-right
        (0.5, 0.5),  # Center
        (0.0, 1.0),  # Bottom-left
        (1.0, 1.0),  # Bottom-right
    ]

    print("Test Positions: camera (x, y) -> screen (x, y)\n")

    # Default configuration (camera facing user)
    print("1. Default Configuration (Camera Facing User):")
    print("   flip_x=False, flip_y=True (raising hand = cursor up)")
    detector.configure_coordinate_mapping(flip_x=False, flip_y=True)

    for cam_x, cam_y in test_positions:
        screen_x, screen_y = detector._map_coordinates(cam_x, cam_y)
        print("3.1f")

    print("\n2. Mirrored Configuration (like looking in mirror):")
    print("   flip_x=True, flip_y=True")
    detector.configure_coordinate_mapping(flip_x=True, flip_y=True)

    for cam_x, cam_y in test_positions:
        screen_x, screen_y = detector._map_coordinates(cam_x, cam_y)
        print("3.1f")

    print("\n3. Direct Mapping (no flipping):")
    print("   flip_x=False, flip_y=False")
    detector.configure_coordinate_mapping(flip_x=False, flip_y=False)

    for cam_x, cam_y in test_positions:
        screen_x, screen_y = detector._map_coordinates(cam_x, cam_y)
        print("3.1f")

    print("\n=== Natural Hand Movement ===")
    print("With default settings (flip_y=True):")
    print("- Extend left hand left → cursor moves left ✓")
    print("- Extend right hand right → cursor moves right ✓")
    print("- Raise hand higher → cursor moves up ✓")
    print("- Lower hand → cursor moves down ✓")

if __name__ == "__main__":
    demo_coordinate_mapping()