#!/usr/bin/env python3
"""
Linux Clipboard Manager

A robust clipboard manager for Ubuntu with PyQt6 GUI and SQLite storage.

Usage:
    # Start the background tray process (run once at login)
    python clipboard_manager.py --tray

    # Show the note popup (bind this to a hotkey like Super+Shift+Z)
    python clipboard_manager.py --popup

    # Open the manager window
    python clipboard_manager.py --manager

    # Start tray and show popup (for testing)
    python clipboard_manager.py --tray --popup
"""

import sys
import argparse
from pathlib import Path


def main() -> int:
    """Main entry point for the clipboard manager."""
    parser = argparse.ArgumentParser(
        description="Linux Clipboard Manager with PyQt6 and SQLite"
    )
    parser.add_argument(
        "--tray",
        action="store_true",
        help="Start the system tray background process"
    )
    parser.add_argument(
        "--popup",
        action="store_true",
        help="Show the note popup dialog"
    )
    parser.add_argument(
        "--manager",
        action="store_true",
        help="Open the clipboard manager window"
    )
    parser.add_argument(
        "--init",
        action="store_true",
        help="Initialize the database and exit"
    )

    args = parser.parse_args()

    # If no arguments provided, show help
    if not any([args.tray, args.popup, args.manager, args.init]):
        parser.print_help()
        return 0

    script_dir = Path(__file__).parent

    # Initialize database if needed
    if args.init or args.tray:
        from database import init_db
        init_db()
        print("Database initialized at ~/.config/clipboard-manager/clips.db")

        if args.init:
            return 0

    # Start tray process
    if args.tray:
        from tray import run_tray
        return run_tray()

    # Show popup
    if args.popup:
        from popup import show_popup
        return show_popup()

    # Open manager
    if args.manager:
        from manager import show_manager
        show_manager()
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
