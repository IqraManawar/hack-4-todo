"""
Todo Application - Entry Point

Phase 1 of the "Evolution of Todo" hackathon project.
A simple in-memory console todo application.

Usage:
    uv run python src/main.py
    python3 -m src.main
    python3 src/main.py
"""

import sys
from pathlib import Path

# Add src directory to path for direct execution
if __name__ == "__main__":
    src_dir = Path(__file__).parent.parent
    if str(src_dir) not in sys.path:
        sys.path.insert(0, str(src_dir))

from src.ui import run_app


def main() -> None:
    """Start the todo application."""
    run_app()


if __name__ == "__main__":
    main()
