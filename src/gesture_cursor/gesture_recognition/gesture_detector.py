"""Gesture detection module."""

import logging
from typing import Any, Dict, List, Tuple

import cv2
import mediapipe as mp
import numpy as np

logger = logging.getLogger(__name__)


class GestureDetector:
    """Detects gestures from camera frames."""

    def __init__(self) -> None:
        logger.info("Initializing GestureDetector")
        self.hands = mp.solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=2,  # Allow up to 2 hands
            min_detection_confidence=0.5,  # Lower threshold for detection
            min_tracking_confidence=0.3    # Lower threshold for tracking
        )
        logger.info("GestureDetector initialized")

        # Coordinate mapping configuration for camera-to-screen
        self.flip_x = True   # Mirror X coordinate (camera left = screen right)
        self.flip_y = True   # Flip Y coordinate (raise hand = cursor up)

    def _map_coordinates(self, x: float, y: float) -> Tuple[float, float]:
        """
        Map camera coordinates to screen coordinates.

        Args:
            x: Camera X coordinate (0-1, left to right)
            y: Camera Y coordinate (0-1, top to bottom)

        Returns:
            Mapped (x, y) coordinates for screen space
        """
        mapped_x = 1.0 - x if self.flip_x else x
        mapped_y = 1.0 - y if self.flip_y else y

        logger.debug(f"Coordinate mapping: camera ({x:.3f}, {y:.3f}) -> screen ({mapped_x:.3f}, {mapped_y:.3f})")
        return mapped_x, mapped_y

    def configure_coordinate_mapping(self, flip_x: bool = False, flip_y: bool = True) -> None:
        """
        Configure coordinate mapping for camera-to-screen transformation.

        Args:
            flip_x: Whether to mirror X coordinate (left-right flip)
            flip_y: Whether to flip Y coordinate (raise hand = cursor up)
        """
        self.flip_x = flip_x
        self.flip_y = flip_y
        logger.info(f"Coordinate mapping configured: flip_x={flip_x}, flip_y={flip_y}")

    def detect_gestures(self, frame: np.ndarray) -> List[Dict[str, Any]]:
        """Detect gestures in the given frame."""
        logger.debug(f"Processing frame with shape: {frame.shape}")
        logger.debug(f"Frame stats - min: {frame.min()}, max: {frame.max()}, mean: {frame.mean():.2f}")

        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)

        logger.debug(f"MediaPipe results: multi_hand_landmarks={results.multi_hand_landmarks is not None}")
        if results.multi_hand_landmarks:
            logger.debug(f"Number of hands detected: {len(results.multi_hand_landmarks)}")

        gestures = []
        if results.multi_hand_landmarks:
            logger.debug(f"Detected {len(results.multi_hand_landmarks)} hands")
            for hand_landmarks in results.multi_hand_landmarks:
                # Simple gesture detection logic
                gesture = self._classify_gesture(hand_landmarks)
                gestures.append(gesture)
                logger.info(f"Detected gesture: {gesture}")
        else:
            logger.debug("No hands detected")

        logger.debug(f"Returning gestures: {gestures}")
        return gestures

    def _classify_gesture(self, hand_landmarks: Any) -> Dict[str, Any]:
        """Classify the gesture based on hand landmarks."""
        # Extract key landmarks
        landmarks = hand_landmarks.landmark

        # Get fingertip positions (MediaPipe hand landmarks)
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        pinky_tip = landmarks[20]

        # Get finger base positions
        thumb_base = landmarks[2]
        index_base = landmarks[5]
        middle_base = landmarks[9]
        ring_base = landmarks[13]
        pinky_base = landmarks[17]

        # Get finger MCP joints (knuckle positions)
        thumb_mcp = landmarks[2]
        index_mcp = landmarks[5]
        middle_mcp = landmarks[9]

        # Check if fingers are extended (tip is above base in Y coordinate)
        fingers_extended = [
            index_tip.y < index_base.y,   # Index finger
            middle_tip.y < middle_base.y, # Middle finger
            ring_tip.y < ring_base.y,    # Ring finger
            pinky_tip.y < pinky_base.y,   # Pinky finger
        ]

        # Check thumb extension (thumb is more complex due to sideways orientation)
        thumb_extended = thumb_tip.x > thumb_mcp.x  # Thumb extends to the right

        extended_count = sum(fingers_extended)

        # Advanced gesture detection
        if extended_count == 0 and not thumb_extended:
            gesture_type = "fist"  # All fingers closed
        elif extended_count == 1 and fingers_extended[0] and not thumb_extended:
            gesture_type = "point"  # Only index finger extended
        elif extended_count == 1 and fingers_extended[0] and thumb_extended:
            # Check if thumb and index are close (pinch gesture)
            thumb_index_distance = ((thumb_tip.x - index_tip.x)**2 + (thumb_tip.y - index_tip.y)**2)**0.5
            if thumb_index_distance < 0.1:  # Threshold for pinch
                gesture_type = "left_click"
            else:
                gesture_type = "point"  # Index extended but not pinching
        elif extended_count == 1 and fingers_extended[1] and thumb_extended:
            # Check if thumb and middle are close
            thumb_middle_distance = ((thumb_tip.x - middle_tip.x)**2 + (thumb_tip.y - middle_tip.y)**2)**0.5
            if thumb_middle_distance < 0.1:  # Threshold for pinch
                gesture_type = "right_click"
            else:
                gesture_type = "unknown"
        elif extended_count >= 3:
            gesture_type = "open_hand"
        else:
            gesture_type = "unknown"

        # Use index finger position for cursor (normalized 0-1)
        raw_cursor_x = index_tip.x
        raw_cursor_y = index_tip.y

        # Map camera coordinates to screen coordinates
        cursor_x, cursor_y = self._map_coordinates(raw_cursor_x, raw_cursor_y)

        gesture = {
            "type": gesture_type,
            "position": (cursor_x, cursor_y),
            "confidence": sum(fingers_extended) / 4.0,  # Simple confidence based on extended fingers
            "fingers_extended": fingers_extended,
            "thumb_extended": thumb_extended
        }

        logger.debug(f"Classified gesture: {gesture}")
        return gesture
