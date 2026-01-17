#!/usr/bin/env python3
"""Script to run the gesture cursor demo."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from gesture_cursor.main import main

if __name__ == "__main__":
    main()