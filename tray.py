"""System tray icon using AyatanaAppIndicator3."""

import sys
import os
import fcntl
import subprocess
from pathlib import Path

import gi
gi.require_version('AyatanaAppIndicator3', '0.1')
from gi.repository import GLib, AyatanaAppIndicator3, Gtk

from database import init_db, get_recent_clips, get_clip_by_id
from clipboard_utils import set_clipboard


LOCK_FILE = Path.home() / ".config" / "clipboard-manager" / "tray.lock"


def is_another_instance_running() -> bool:
    """Check if another tray instance is already running.

    Returns:
        True if another instance holds the lock
    """
    LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)

    try:
        lock_fd = open(LOCK_FILE, 'w')
        fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        # Keep the file descriptor open to maintain the lock
        is_another_instance_running._lock_fd = lock_fd
        return False
    except (IOError, OSError):
        return True


def release_lock() -> None:
    """Release the single-instance lock."""
    try:
        if hasattr(is_another_instance_running, '_lock_fd'):
            fcntl.flock(is_another_instance_running._lock_fd, fcntl.LOCK_UN)
            is_another_instance_running._lock_fd.close()
    except Exception:
        pass


class ClipboardTray:
    """System tray application for clipboard management."""

    def __init__(self):
        self.menu = Gtk.Menu()
        self.indicator = None
        self._last_menu_signature = None
        self.setup_indicator()

    def setup_indicator(self) -> None:
        """Set up the AyatanaAppIndicator."""
        # Create the app indicator
        self.indicator = AyatanaAppIndicator3.Indicator.new(
            "clipboard-manager",
            "accessories-clipboard",  # Icon name from icon theme
            AyatanaAppIndicator3.IndicatorCategory.APPLICATION_STATUS
        )

        self.indicator.set_status(AyatanaAppIndicator3.IndicatorStatus.ACTIVE)
        self.indicator.set_title("Clipboard Manager")

        # Build the menu
        self.refresh_menu()

        self.indicator.set_menu(self.menu)

    def refresh_menu(self) -> bool:
        """Refresh the tray menu with recent clips."""
        # Skip rebuild if nothing has changed to avoid menu flicker while open.
        clips = get_recent_clips(10)
        signature = [
            (clip_id, content, note, timestamp)
            for clip_id, content, note, timestamp in clips
        ]
        if signature == self._last_menu_signature:
            return True

        self._last_menu_signature = signature

        # Clear existing items
        for item in self.menu.get_children():
            self.menu.remove(item)

        if clips:
            # Add clip items
            for clip_id, content, note, timestamp in clips:
                display_text = note if note else self._truncate_content(content)

                menu_item = Gtk.MenuItem(label=display_text)
                menu_item.connect("activate", self.on_clip_clicked, clip_id)

                # Tooltip with full content preview
                tooltip = content[:200].replace('\n', ' ')
                if len(content) > 200:
                    tooltip += "..."
                menu_item.set_tooltip_text(tooltip)

                self.menu.append(menu_item)

            # Separator
            self.menu.append(Gtk.SeparatorMenuItem())

        # View All option
        view_all = Gtk.MenuItem(label="📋 View All...")
        view_all.connect("activate", self.on_view_all)
        self.menu.append(view_all)

        # Separator
        self.menu.append(Gtk.SeparatorMenuItem())

        # Quit option
        quit_item = Gtk.MenuItem(label="Quit")
        quit_item.connect("activate", self.on_quit)
        self.menu.append(quit_item)

        self.menu.show_all()
        return True

    def _truncate_content(self, content: str, max_length: int = 40) -> str:
        """Truncate content for display in menu."""
        # Replace newlines and extra spaces
        single_line = ' '.join(content.split())

        if len(single_line) <= max_length:
            return single_line

        return single_line[:max_length - 3] + "..."

    def on_clip_clicked(self, widget, clip_id: int) -> None:
        """Handle clip menu item click."""
        try:
            clip = get_clip_by_id(clip_id)
            if clip:
                _, content, _, _ = clip
                set_clipboard(content)

                # Show notification
                self.show_notification("Copied to clipboard!")

                # Force one refresh on next tick.
                self._last_menu_signature = None
                GLib.timeout_add(200, self.refresh_menu)
            else:
                self.show_notification("Clip not found")
        except Exception as e:
            self.show_notification(f"Copy failed: {e}")

    def on_view_all(self, widget) -> None:
        """Open the manager window."""
        try:
            # Launch manager.py as a separate process
            script_dir = Path(__file__).parent
            manager_path = script_dir / "manager.py"

            subprocess.Popen(
                [sys.executable, str(manager_path)],
                start_new_session=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        except Exception as e:
            self.show_notification(f"Open failed: {e}")

    def on_quit(self, widget) -> None:
        """Quit the tray application."""
        release_lock()
        Gtk.main_quit()

    def show_notification(self, message: str) -> None:
        """Show a desktop notification."""
        try:
            subprocess.Popen(
                [
                    "notify-send",
                    "-i", "accessories-clipboard",
                    "-t", "1500",
                    "Clipboard Manager",
                    message
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        except Exception:
            pass  # Notifications are optional

    def run(self) -> None:
        """Run the tray application main loop."""
        # Initialize database
        init_db()

        # Set up periodic menu refresh (every 2 seconds)
        GLib.timeout_add(2000, self.refresh_menu)

        Gtk.main()


def run_tray() -> int:
    """Run the tray application.

    Returns:
        Exit code (1 if another instance is running, 0 otherwise)
    """
    if is_another_instance_running():
        print("Another instance of clipboard manager tray is already running.")
        return 1

    # Set up signal handlers for clean shutdown
    import signal

    def signal_handler(signum, frame):
        release_lock()
        Gtk.main_quit()

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    tray = ClipboardTray()
    tray.run()

    return 0
