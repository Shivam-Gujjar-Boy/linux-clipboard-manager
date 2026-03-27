"""Clipboard utilities for X11 and Wayland support."""

import subprocess
import shutil
from enum import Enum


class SelectionType(Enum):
    """Type of clipboard selection."""
    PRIMARY = "primary"  # Highlighted text (middle-click paste)
    CLIPBOARD = "clipboard"  # Ctrl+C clipboard


def _get_display_server() -> str:
    """Detect the display server type.

    Returns:
        'wayland' or 'x11'
    """
    session_type = subprocess.run(
        ["bash", "-c", "echo $XDG_SESSION_TYPE"],
        capture_output=True,
        text=True
    ).stdout.strip().lower()

    if session_type == "wayland":
        return "wayland"

    # Fallback: check for Wayland display
    if subprocess.run(
        ["bash", "-c", "echo $WAYLAND_DISPLAY"],
        capture_output=True,
        text=True
    ).stdout.strip():
        return "wayland"

    return "x11"


def _check_command(cmd: str) -> bool:
    """Check if a command is available in PATH."""
    return shutil.which(cmd) is not None


def _run_command(args: list[str], input_text: str | None = None) -> str:
    """Run a command and return its output.

    Args:
        args: Command arguments
        input_text: Optional text to pipe to stdin

    Returns:
        Command stdout

    Raises:
        subprocess.CalledProcessError: If command fails
    """
    result = subprocess.run(
        args,
        input=input_text,
        capture_output=True,
        text=True,
        timeout=5
    )
    result.check_returncode()
    return result.stdout


def get_clipboard_content(selection: SelectionType = SelectionType.CLIPBOARD) -> str:
    """Get content from the system clipboard.

    Args:
        selection: Which clipboard selection to read from

    Returns:
        The clipboard content as a string

    Raises:
        RuntimeError: If no suitable clipboard tool is available
        subprocess.CalledProcessError: If clipboard read fails
    """
    display_server = _get_display_server()

    if display_server == "wayland":
        # Wayland: use wl-paste
        if not _check_command("wl-paste"):
            raise RuntimeError(
                "wl-clipboard not found. Install with: sudo apt install wl-clipboard"
            )

        args = ["wl-paste", "-n"]  # -n: no trailing newline
        if selection == SelectionType.PRIMARY:
            args.insert(1, "--primary")

        return _run_command(args)

    else:
        # X11: use xclip
        if not _check_command("xclip"):
            raise RuntimeError(
                "xclip not found. Install with: sudo apt install xclip"
            )

        args = ["xclip", "-selection", selection.value, "-o"]
        return _run_command(args)


def set_clipboard_content(
    text: str,
    selection: SelectionType = SelectionType.CLIPBOARD
) -> None:
    """Set content to the system clipboard.

    Args:
        text: Text to copy to clipboard
        selection: Which clipboard selection to write to

    Raises:
        RuntimeError: If no suitable clipboard tool is available
        subprocess.CalledProcessError: If clipboard write fails
    """
    display_server = _get_display_server()

    if display_server == "wayland":
        # Wayland: use wl-copy
        if not _check_command("wl-copy"):
            raise RuntimeError(
                "wl-clipboard not found. Install with: sudo apt install wl-clipboard"
            )

        args = ["wl-copy", "-n"]  # -n: no trailing newline
        if selection == SelectionType.PRIMARY:
            args.insert(1, "--primary")

        _run_command(args, input_text=text)

    else:
        # X11: use xclip
        if not _check_command("xclip"):
            raise RuntimeError(
                "xclip not found. Install with: sudo apt install xclip"
            )

        args = ["xclip", "-selection", selection.value]
        # xclip can keep running to own the selection; do not block waiting for exit.
        proc = subprocess.Popen(
            args,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
            start_new_session=True,
        )

        if proc.stdin is not None:
            proc.stdin.write(text)
            proc.stdin.close()


def get_primary_selection() -> str:
    """Get the current PRIMARY selection (highlighted text).

    Returns:
        The primary selection content

    Raises:
        RuntimeError: If no suitable clipboard tool is available
        subprocess.CalledProcessError: If read fails or selection is empty
    """
    return get_clipboard_content(SelectionType.PRIMARY)


def get_clipboard() -> str:
    """Get the current CLIPBOARD content (Ctrl+C).

    Returns:
        The clipboard content

    Raises:
        RuntimeError: If no suitable clipboard tool is available
        subprocess.CalledProcessError: If read fails or clipboard is empty
    """
    return get_clipboard_content(SelectionType.CLIPBOARD)


def set_primary(text: str) -> None:
    """Set the PRIMARY selection.

    Args:
        text: Text to set as primary selection
    """
    set_clipboard_content(text, SelectionType.PRIMARY)


def set_clipboard(text: str) -> None:
    """Set the CLIPBOARD content.

    Args:
        text: Text to copy to clipboard
    """
    set_clipboard_content(text, SelectionType.CLIPBOARD)
