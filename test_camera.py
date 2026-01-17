#!/usr/bin/env python3
"""Simple camera test script."""

import cv2
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from gesture_cursor.camera.camera_manager import CameraManager

def test_camera():
    print("Testing camera...")
    manager = CameraManager()

    try:
        manager.initialize()
        print("Camera initialized successfully")

        for i in range(5):
            frame = manager.capture_frame()
            if frame is not None:
                print(f"Frame {i+1}: shape {frame.shape}")
            else:
                print(f"Frame {i+1}: None")
            import time
            time.sleep(0.5)

    except Exception as e:
        print(f"Error: {e}")
    finally:
        manager.release()
        print("Camera released")

if __name__ == "__main__":
    test_camera()