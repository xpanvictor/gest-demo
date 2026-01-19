"""Main entry point for the gesture cursor system."""

import logging
import time

from gesture_cursor.camera.camera_manager import CameraManager
from gesture_cursor.cursor_control.cursor_controller import CursorController
from gesture_cursor.device.device_manager import DeviceManager
from gesture_cursor.gesture_recognition.gesture_detector import GestureDetector
from gesture_cursor.screen.screen_manager import ScreenManager

logging.basicConfig(level=logging.DEBUG, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def main() -> None:
    """Run the gesture cursor demo."""
    logger.info("Starting gesture cursor system...")

    # Initialize screen manager first
    screen_manager = ScreenManager()
    screen_manager.initialize()

    # Validate screen mapping
    if not screen_manager.validate_mapping():
        logger.error("Screen mapping validation failed")
        return

    device_manager = DeviceManager()
    camera_manager = CameraManager()
    gesture_detector = GestureDetector()

    # Configure coordinate mapping for camera facing user
    # flip_y=True: raising hand moves cursor up (natural)
    # flip_x=True: camera left = screen right (compensates for typical webcam mirroring)
    gesture_detector.configure_coordinate_mapping(flip_x=True, flip_y=True)

    cursor_controller = CursorController()

    logger.info("Initializing components...")
    # Initialize components
    device_manager.initialize()
    logger.info("Device manager initialized")

    try:
        camera_manager.initialize()
        logger.info("Camera manager initialized")
    except RuntimeError as e:
        logger.error(f"Camera initialization failed: {e}")
        logger.info("Continuing without camera for demo purposes...")
        return

    logger.info("Gesture detector initialized")
    logger.info("Cursor controller initialized")

    logger.info("Starting main loop...")
    try:
        frame_count = 0
        consecutive_failures = 0
        max_consecutive_failures = 10

        while True:
            frame = camera_manager.capture_frame()
            if frame is None:
                consecutive_failures += 1
                logger.warning(f"No frame captured (failure {consecutive_failures}/{max_consecutive_failures})")
                if consecutive_failures >= max_consecutive_failures:
                    logger.error("Too many consecutive frame capture failures, exiting")
                    break
                time.sleep(0.1)  # Brief pause before retry
                continue

            consecutive_failures = 0  # Reset failure count
            logger.debug(f"Frame captured: {frame.shape}")
            gestures = gesture_detector.detect_gestures(frame)
            logger.debug(f"Detected gestures: {gestures}")
            cursor_controller.update_cursor(gestures)

            frame_count += 1
            if frame_count % 30 == 0:  # Log every 30 frames
                logger.info(f"Processed {frame_count} frames")

            # Control frame rate to ~30 FPS
            time.sleep(1/30)

    except KeyboardInterrupt:
        logger.info("Shutting down...")

    finally:
        camera_manager.release()
        device_manager.shutdown()
        logger.info("Shutdown complete")


if __name__ == "__main__":
    main()
