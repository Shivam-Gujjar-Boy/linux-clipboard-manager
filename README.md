# Linux Clipboard Manager

Clipboard manager for Linux desktops with:

- PyQt6 popup to save clipboard text with notes
- Ayatana tray menu for quick access to recent items
- SQLite storage of all clips
- X11 and Wayland clipboard support

This project is tested primarily on Ubuntu/Debian systems.

## Features

- Capture PRIMARY selection (highlighted text) and CLIPBOARD (Ctrl+C)
- Quick note popup for saving context
- Tray menu with recent clips and one-click copy back
- Searchable manager window for full history
- Single-instance tray lock to prevent duplicates

## Quick Setup (Ubuntu/Debian)

1) Clone and enter the project:

```bash
git clone git@github.com:Shivam-Gujjar-Boy/linux-clipboard-manager.git
cd clipboard-manager
```

2) Install system packages:

```bash
sudo apt update
sudo apt install -y \
    python3 python3-venv python3-dev \
    xclip wl-clipboard \
    gir1.2-ayatanaappindicator3-0.1 \
    libgirepository1.0-dev libcairo2-dev pkg-config \
    libxcb-cursor0
```

3) Create virtual environment and install Python packages:

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PyGObject fails to build on your distro, install a compatible version:

```bash
python -m pip install "PyGObject<3.50"
```

4) Initialize database:

```bash
python clipboard_manager.py --init
```

## Running the App

Start tray process:

```bash
python clipboard_manager.py --tray
```

Show popup directly:

```bash
python clipboard_manager.py --popup
```

Open full manager window:

```bash
python clipboard_manager.py --manager
```

## Optional: Global Command

Create a command so you can run it from anywhere:

```bash
sudo tee /usr/local/bin/clipboard-manager >/dev/null << 'EOF'
#!/bin/bash
/absolute/path/to/clipboard-manager/venv/bin/python /absolute/path/to/clipboard-manager/clipboard_manager.py "$@"
EOF
sudo chmod +x /usr/local/bin/clipboard-manager
```

Then use:

```bash
clipboard-manager --tray
clipboard-manager --popup
clipboard-manager --manager
```

## Hotkey Setup (GNOME)

### GUI method

1. Open Settings -> Keyboard -> View and Customize Shortcuts
2. Add custom shortcut:
     - Name: Clipboard Manager Popup
     - Command: clipboard-manager --popup
3. Set binding: Super+Shift+Z

### CLI method

```bash
gsettings set org.gnome.settings-daemon.plugins.media-keys custom-keybindings "['/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/clipboard-manager/']"
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/clipboard-manager/ name "Clipboard Manager"
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/clipboard-manager/ command "clipboard-manager --popup"
gsettings set org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/clipboard-manager/ binding '<Super><Shift>Z'
```

## Autostart Setup

Create:

```bash
mkdir -p ~/.config/autostart
cat > ~/.config/autostart/clipboard-manager.desktop << 'EOF'
[Desktop Entry]
Type=Application
Name=Clipboard Manager
Exec=clipboard-manager --tray
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
StartupNotify=false
EOF
```

If you did not create the global command, replace Exec with:

```text
/absolute/path/to/clipboard-manager/venv/bin/python /absolute/path/to/clipboard-manager/clipboard_manager.py --tray
```

## Troubleshooting

- Hotkey does nothing:
    - Verify binding is exactly <Super><Shift>Z
    - Verify custom command is valid by running it in terminal

- Popup fails with Qt xcb plugin error:
    - Install libxcb-cursor0

- Tray item click does not copy:
    - Confirm xclip is installed
    - Confirm you are in a desktop session with DISPLAY available

- Tray icon does not appear:
    - Ensure your desktop supports AppIndicator
    - Reinstall gir1.2-ayatanaappindicator3-0.1

## File Structure

```text
clipboard-manager/
|-- clipboard_manager.py
|-- clipboard_utils.py
|-- database.py
|-- manager.py
|-- popup.py
|-- tray.py
|-- requirements.txt
`-- README.md
```

## Data Storage

Database path:

```text
~/.config/clipboard-manager/clips.db
```

## Workflow

1. Highlight text or copy text
2. Press Super+Shift+Z
3. Add note and save
4. Use tray menu to copy previous clips
5. Use manager window for search and cleanup
