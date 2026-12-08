# Lana's Thonny Plugin

A collection of VS Code-inspired and productivity plugins for the [Thonny Python IDE](https://thonny.org/).

## Features

- **VS Code Editing** (`vscode_editing`) — VS Code-style editing shortcuts and behaviors.
- **VS Code Find** (`vscode_find`) — Enhanced find & replace experience inspired by VS Code.
- **VS Code Theme** (`vscode_theme`) — Dark/light themes modeled after VS Code.
- **VS Code Duplicate** (`vscode_dup`) — Line/selection duplication shortcuts.
- **VS Code Minimap** (`minimap_vscode`) — Code minimap sidebar for quick navigation.
- **VS Code Shell** (`shell-vscode`) — Integrated terminal/shell experience *(CPython 3.14 x64)*.
- **Auto Save** (`autosave`) — Automatic file saving.
- **Discord RPC** (`discord_rpc`) — Discord Rich Presence integration for Thonny.
- **Drag and Drop** (`drag-and-drop`) — Drag-and-drop file support.
- **Realtime Linter** (`thonny_linter`) — Live linting feedback in the editor.
- **CodeSnap** (`codesnap`) — Create clean, shareable screenshots of your code snippets.

## Installation

### Option 1: Windows Installer (Recommended)
1. Download the latest `lana-thonny-plugin.exe` from the [Releases](../../releases) page.
2. Run the installer and choose **Install Semua Plugin** (Full) or **Pilih Plugin Sendiri** (Custom) to select individual plugins.
3. Restart Thonny.

### Option 2: Install via pip (Recommended for Developers)
1. Clone this repository:
   ```bash
   git clone https://github.com/<username>/lana-thonny-plugin.git
   cd lana-thonny-plugin
   ```
2. Install with Thonny's Python or your environment:
   ```bash
   pip install .
   ```
   This will automatically install all required dependencies (`pypresence`, `tkinterdnd2`, `pyte`, `pywinpty`, `wcwidth`).

### Option 3: Manual Installation
1. Copy the desired plugin folders from `src/thonnycontrib/` into your Thonny plugins directory:
   - Windows: `%APPDATA%\Thonny\plugins\`
2. Restart Thonny.

## Building the Installer

The Windows installer is built using [Inno Setup](https://jrsoftware.org/isinfo.php) with `installer.iss` or `installer-lana-plugins.iss`.

## License

This project is licensed under the [MIT License](LICENSE).
