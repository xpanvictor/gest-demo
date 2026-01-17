"""Gesture detection module."""

import logging
from typing import Any, Dict, List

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
        index_base = landmarks[5]
        middle_base = landmarks[9]
        ring_base = landmarks[13]
        pinky_base = landmarks[17]

        # Simple gesture detection: check if fingers are extended
        fingers_extended = [
            index_tip.y < index_base.y,   # Index finger
            middle_tip.y < middle_base.y, # Middle finger
            ring_tip.y < ring_base.y,    # Ring finger
            pinky_tip.y < pinky_base.y,   # Pinky finger
        ]

        extended_count = sum(fingers_extended)

        # Determine gesture type
        if extended_count >= 3:
            gesture_type = "open_hand"
        elif extended_count == 1 and fingers_extended[0]:  # Only index extended
            gesture_type = "point"
        elif extended_count == 0:
            gesture_type = "fist"
        else:
            gesture_type = "unknown"

        # Use index finger position for cursor (normalized 0-1)
        cursor_x = index_tip.x
        cursor_y = index_tip.y

        gesture = {
            "type": gesture_type,
            "position": (cursor_x, cursor_y),
            "confidence": sum(fingers_extended) / 4.0,  # Simple confidence based on extended fingers
            "fingers_extended": fingers_extended
        }

        logger.debug(f"Classified gesture: {gesture}")
        return gesture
