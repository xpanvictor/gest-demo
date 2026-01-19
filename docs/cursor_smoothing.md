# Cursor Smoothing with One Euro Filter

## Overview

The gesture cursor system implements cursor smoothing using the **One Euro Filter** to reduce jitter and provide smooth cursor movement while maintaining responsiveness to intentional gestures.

## Coordinate Mapping

### Camera-to-Screen Coordinate Transformation

The system includes proper coordinate mapping to ensure natural cursor movement when using a camera facing the user:

#### Coordinate Systems
- **Camera Coordinates**: MediaPipe provides normalized coordinates (0.0-1.0)
  - X: 0.0 = left edge, 1.0 = right edge
  - Y: 0.0 = top edge, 1.0 = bottom edge
- **Screen Coordinates**: Mapped to display coordinates
  - Configurable flipping for natural hand-to-cursor mapping

#### Default Mapping Configuration
```python
# For camera facing user (default settings)
flip_x = False  # Natural left-right mapping
flip_y = True   # Raising hand moves cursor up
```

#### Mapping Examples
- Camera position (0.2, 0.3) with default mapping → Screen position (0.2, 0.7)
- Left hand extends left → Cursor moves left
- Hand raised higher → Cursor moves up

## One Euro Filter Algorithm

The One Euro Filter is a low-pass filter specifically designed for interactive systems that need to:
- Reduce noise and jitter in high-frequency input signals
- Maintain responsiveness to quick, intentional movements
- Adapt filtering strength based on movement speed

### Mathematical Foundation

The filter uses two cascaded low-pass filters:
1. **Value Filter**: Smooths the input signal
2. **Derivative Filter**: Estimates movement speed for adaptive filtering

The cutoff frequency adapts based on movement speed:
```
cutoff = min_cutoff + beta * |derivative|
```

Where:
- `min_cutoff`: Minimum cutoff frequency (higher = more smoothing)
- `beta`: Cutoff slope (higher = more adaptive to speed)
- `derivative`: Estimated rate of change

### Implementation Details

#### Filter Parameters
- **Frequency**: 30 Hz (matches camera frame rate)
- **Min Cutoff**: 2.0 Hz (balances smoothness vs responsiveness)
- **Beta**: 0.5 (moderate adaptation to movement speed)

#### Coordinate Processing
- X and Y coordinates are filtered independently
- Input: Normalized coordinates (0.0-1.0)
- Output: Smoothed normalized coordinates
- Conversion to screen coordinates happens after filtering

## Usage in Gesture System

### Integration Points
1. **Gesture Detection**: Raw hand landmark coordinates extracted
2. **Coordinate Normalization**: Hand positions converted to 0-1 screen space
3. **Smoothing Application**: One Euro Filter applied to normalized coordinates
4. **Screen Mapping**: Smoothed coordinates mapped to screen pixels
5. **Cursor Movement**: PyAutoGUI moves cursor to smoothed position

### Reset Mechanism
The filter state resets when:
- New gesture tracking begins
- Hand detection is lost and regained
- Explicit reset is requested

## Performance Characteristics

### Latency
- Minimal added latency (~1-2 frames)
- Real-time processing at 30 FPS

### Responsiveness
- Quick movements: Filter adapts to maintain responsiveness
- Slow movements: Increased smoothing reduces jitter
- Stationary positions: High smoothing for stability

### Memory Usage
- Lightweight: Few floating-point values per coordinate
- Independent X/Y filtering: No cross-coordinate interference

## Tuning Guidelines

### For More Smoothing
- Increase `min_cutoff` (e.g., 3.0-5.0)
- Increase `beta` (e.g., 0.7-1.0)

### For More Responsiveness
- Decrease `min_cutoff` (e.g., 1.0-1.5)
- Decrease `beta` (e.g., 0.3-0.4)

### For Different Frame Rates
- Adjust `freq` parameter to match actual frame rate
- Higher frame rates allow more aggressive filtering

## Alternative Smoothing Approaches

### Exponential Moving Average (EMA)
- Simpler but less adaptive
- Fixed smoothing strength
- Lower computational cost

### Kalman Filter
- More sophisticated state estimation
- Handles prediction and measurement uncertainty
- Higher computational cost

### Savitzky-Golay Filter
- Polynomial smoothing over sliding window
- Good for removing high-frequency noise
- Fixed window size may cause latency

## Future Enhancements

### Adaptive Parameters
- Dynamic adjustment based on gesture confidence
- User preference profiles
- Context-aware smoothing (fast for pointing, smooth for drawing)

### Multi-Point Smoothing
- Smooth entire gesture trajectories
- Path prediction for reduced latency
- Gesture-specific smoothing profiles

### Hardware Acceleration
- GPU-accelerated filtering for high frame rates
- SIMD optimizations for multiple coordinate filtering