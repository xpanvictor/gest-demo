# Gesture Cursor System

A modular gesture-controlled cursor system demo.

## Features

- Modular design for easy extension
- Support for multiple cameras and devices
- Strict Python typing
- Gesture recognition using MediaPipe
- Cross-platform cursor control

## Installation

```bash
pip install -e .
```

## Usage

Before running, ensure camera permissions are granted to Terminal/Python on macOS.

```bash
python run_demo.py
```

Or install and run:

```bash
pip install -e .
python -m gesture_cursor.main
```

## Development

### Setup

1. Clone the repository
2. Install dependencies: `pip install -e .`
3. Run tests: `pytest`
4. Lint: `ruff check src/ tests/`
5. Type check: `mypy src/`

### Project Structure

- `src/gesture_cursor/`: Main package
  - `camera/`: Camera management
  - `gesture_recognition/`: Gesture detection
  - `cursor_control/`: Cursor movement
  - `device/`: Device-specific operations
  - `utils/`: Utility functions
- `tests/`: Unit tests
- `docs/`: Documentation
- `scripts/`: Helper scripts

## Considerations, Improvements & Algorithms

### Cursor Smoothing
The system implements **One Euro Filter** for smooth cursor movement that reduces jitter while maintaining responsiveness. See [Cursor Smoothing Documentation](docs/cursor_smoothing.md) for detailed implementation and tuning guidelines.

### Coordinate Mapping
**Camera-to-screen coordinate transformation** ensures natural cursor movement:
- Raising your hand moves the cursor up
- Left/right hand movements map naturally to screen positions
- Configurable flipping options for different camera orientations

### Gesture Recognition
- **MediaPipe Hands**: Real-time hand landmark detection
- **Supported Gestures**: Point, open hand, fist
- **Confidence Thresholds**: Adjustable detection and tracking confidence

### Performance Optimizations
- **Frame Rate Control**: 30 FPS processing with controlled timing
- **Modular Architecture**: Easy extension for new cameras, devices, and gestures
- **Type Safety**: Strict Python typing with mypy validation

### Future Enhancements
- Multi-camera support with automatic switching
- Extended gesture vocabulary (pinch, swipe, rotate)
- Click and drag gesture implementation
- Hardware acceleration for improved performance

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes with proper typing
4. Add tests
5. Run lint and tests
6. Submit a pull request

## License

MIT
