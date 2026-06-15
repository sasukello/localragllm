#!/usr/bin/env python3
"""Main entry point for running the API server."""

import sys
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

from src.api.main import run

if __name__ == "__main__":
    run()











