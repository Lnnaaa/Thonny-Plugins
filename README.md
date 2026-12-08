# Thonny VS Code Suite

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
Download from the [Releases](../../releases) page:
- **`thonny-vscode-suite-setup.exe`** — Installs the all-in-one suite (`src/suite`).
- **`thonny-vscode-plugins-setup.exe`** — Lets you pick individual plugins (`src/plugins`) during setup.

Run the installer, follow the steps, and restart Thonny.

### Option 2: Python GUI Installer (`setup.py`)
If you prefer not to use the `.exe` installer, you can run the built-in Python GUI installer:
```bash
git clone https://github.com/Lnnaaa/Thonny-Plugins.git
cd Thonny-Plugins
python setup.py
```
You can choose between **Suite (All-in-One)** or **Custom Plugins**, and it will automatically install required Python packages via `pip`.

### Option 3: Install via `pip`
```bash
pip install .
```
This installs the plugins from `src/plugins` along with all required dependencies (`pypresence`, `tkinterdnd2`, `pyte`, `pywinpty`, `wcwidth`).

### Option 4: Manual Installation
1. Copy the desired plugin folders from `src/plugins/` (or `src/suite/`) into your Thonny plugins directory (`thonnycontrib/`):
   - Windows: `%APPDATA%\Thonny\plugins\thonnycontrib\`
   - macOS: `~/Library/Thonny/plugins/thonnycontrib/`
   - Linux: `~/.config/Thonny/plugins/thonnycontrib/`
2. Restart Thonny.

## Building the Installers

The Windows installers are built using [Inno Setup](https://jrsoftware.org/isinfo.php):
- `installer-plugins.iss` → builds `Output/thonny-vscode-plugins-setup.exe`
- `installer-suite.iss` → builds `Output/thonny-vscode-suite-setup.exe`

## License

This project is licensed under the [MIT License](LICENSE).
