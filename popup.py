"""PyQt6 note popup dialog for capturing clipboard with context."""

import sys
from PyQt6.QtWidgets import (
    QApplication, QDialog, QVBoxLayout, QHBoxLayout,
    QTextEdit, QLineEdit, QPushButton, QLabel, QWidget
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

from database import init_db, save_clip
from clipboard_utils import get_primary_selection, get_clipboard, SelectionType


class NotePopup(QDialog):
    """A frameless, modern popup dialog for adding notes to clipboard content."""

    def __init__(self, content: str = "", prefill_note: str = ""):
        super().__init__(None)
        self.content = content
        self.setup_ui(prefill_note)

    def setup_ui(self, prefill_note: str) -> None:
        """Set up the popup UI."""
        self.setWindowTitle("Clipboard Note")
        self.setFixedSize(450, 350)

        # Frameless window with transparency
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Main container with styling
        container = QWidget(self)
        container.setObjectName("container")
        container.setStyleSheet("""
            #container {
                background-color: #2b2b2b;
                border-radius: 12px;
                border: 1px solid #444444;
            }
        """)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # Header
        header = QLabel("📋 Save Clipboard Item")
        header.setStyleSheet("""
            color: #ffffff;
            font-size: 16px;
            font-weight: bold;
            padding: 0 0 10px 0;
        """)
        layout.addWidget(header)

        # Content preview
        content_label = QLabel("Content:")
        content_label.setStyleSheet("color: #aaaaaa; font-size: 12px;")
        layout.addWidget(content_label)

        self.content_preview = QTextEdit()
        self.content_preview.setPlainText(self.content)
        self.content_preview.setReadOnly(True)
        self.content_preview.setMaximumHeight(80)
        self.content_preview.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #e0e0e0;
                border: 1px solid #444444;
                border-radius: 6px;
                padding: 8px;
                font-family: 'Monospace', monospace;
                font-size: 12px;
            }
            QTextEdit:focus {
                border-color: #5a9eff;
            }
        """)
        layout.addWidget(self.content_preview)

        # Note input
        note_label = QLabel("Note / Context:")
        note_label.setStyleSheet("color: #aaaaaa; font-size: 12px;")
        layout.addWidget(note_label)

        self.note_input = QLineEdit()
        self.note_input.setPlaceholderText("Enter a note to help you remember this...")
        self.note_input.setText(prefill_note)
        self.note_input.setStyleSheet("""
            QLineEdit {
                background-color: #1e1e1e;
                color: #e0e0e0;
                border: 1px solid #444444;
                border-radius: 6px;
                padding: 8px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #5a9eff;
            }
        """)
        layout.addWidget(self.note_input)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        self.save_btn = QPushButton("Save")
        self.save_btn.setFixedHeight(36)
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #5a9eff;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                font-size: 13px;
                font-weight: bold;
                padding: 8px 20px;
            }
            QPushButton:hover {
                background-color: #4a8eef;
            }
            QPushButton:pressed {
                background-color: #3a7edf;
            }
        """)
        self.save_btn.clicked.connect(self.on_save)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedHeight(36)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #444444;
                color: #e0e0e0;
                border: none;
                border-radius: 6px;
                font-size: 13px;
                padding: 8px 20px;
            }
            QPushButton:hover {
                background-color: #555555;
            }
        """)
        cancel_btn.clicked.connect(self.reject)

        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)

        # Set focus to note input
        self.note_input.setFocus()

    def on_save(self) -> None:
        """Handle save button click."""
        note = self.note_input.text().strip()
        save_clip(self.content, note if note else None)
        self.accept()

    def keyPressEvent(self, event) -> None:
        """Handle key presses."""
        if event.key() == Qt.Key.Key_Return or event.key() == Qt.Key.Key_Enter:
            if event.modifiers() == Qt.KeyboardModifier.ControlModifier:
                # Ctrl+Enter to save
                self.on_save()
            else:
                # Just Enter to save
                self.on_save()
        elif event.key() == Qt.Key.Key_Escape:
            self.reject()
        else:
            super().keyPressEvent(event)


def show_popup(content: str = "", note: str = "") -> int:
    """Show the note popup and return the result code.

    Args:
        content: Pre-filled content (if empty, will try to get from PRIMARY selection)
        note: Pre-filled note text

    Returns:
        QDialog.Accepted or QDialog.Rejected
    """
    app = QApplication.instance()
    is_new = app is None

    if is_new:
        app = QApplication(sys.argv)

    # Try to get content from PRIMARY selection first
    if not content:
        try:
            content = get_primary_selection()
        except Exception:
            # Fall back to CLIPBOARD if PRIMARY is empty
            try:
                content = get_clipboard()
            except Exception:
                content = ""

    if not content.strip():
        # No content to save
        if is_new:
            app.quit()
        return QDialog.DialogCode.Rejected

    # Initialize database
    init_db()

    popup = NotePopup(content, note)

    # Center on screen
    screen = app.primaryScreen().geometry()
    popup.move(
        screen.center().x() - popup.width() // 2,
        screen.center().y() - popup.height() // 2
    )

    result = popup.exec()

    if is_new:
        app.quit()

    return result


if __name__ == "__main__":
    sys.exit(show_popup())
