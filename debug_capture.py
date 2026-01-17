#!/usr/bin/env python3
"""Debug script to capture and save a frame for inspection."""

import cv2
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from gesture_cursor.camera.camera_manager import CameraManager

def capture_debug_frame():
    print("Capturing debug frame...")
    manager = CameraManager()

    try:
        manager.initialize()
        print("Camera initialized")

        # Try a few frames to let camera warm up
        for i in range(3):
            frame = manager.capture_frame()
            if frame is not None:
                print(f"Frame {i+1}: shape {frame.shape}")
            else:
                print(f"Frame {i+1}: None")

        # Capture and save the final frame
        frame = manager.capture_frame()
        if frame is not None:
            cv2.imwrite('debug_frame.jpg', frame)
            print("Debug frame saved as 'debug_frame.jpg'")
            print(f"Frame shape: {frame.shape}")
            print(f"Frame dtype: {frame.dtype}")
            print(f"Frame min/max: {frame.min()}/{frame.max()}")
        else:
            print("Failed to capture frame for debugging")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        manager.release()
        print("Camera released")

if __name__ == "__main__":
    capture_debug_frame()