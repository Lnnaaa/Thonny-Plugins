# Thonny VS Code Suite

A collection of VS Code-inspired and productivity plugins for the [Thonny Python IDE](https://thonny.org/).

## Features

<details>
<summary><strong>VS Code Editing</strong> (<code>vscode_editing</code>) — VS Code-style editing shortcuts, auto-close, and line operations.</summary>

Brings familiar VS Code editor ergonomics into Thonny, including smart auto-closing brackets/quotes (`()`, `[]`, `{}`, `""`, `''`), auto-surround on selection, and type-over closers.

**How to use in Thonny:**
- Works automatically in the editor once installed and Thonny is restarted.
- `Ctrl+/` — Toggle line/selection comment
- `Alt+Up` / `Alt+Down` — Move line(s) up or down
- `Shift+Alt+Up` / `Shift+Alt+Down` — Duplicate line(s) up or down
- `Ctrl+Shift+K` — Delete line(s)
- `Ctrl+Enter` / `Ctrl+Shift+Enter` — Insert line below / above
- `Ctrl+L` — Select current line
- `Ctrl+C` / `Ctrl+X` / `Ctrl+V` (without selection) — Copy, cut, or paste the entire line
</details>

<details>
<summary><strong>VS Code Find</strong> (<code>vscode_find</code>) — Enhanced inline Find &amp; Replace bar.</summary>

Replaces the default find dialog with a compact, inline VS Code-style Find &amp; Replace bar with match highlighting and quick navigation.

**How to use in Thonny:**
- Press `Ctrl+F` (`Cmd+F` on macOS) or **Edit → Find (VS Code style)** to open Find.
- Press `Ctrl+H` (`Cmd+Option+F` on macOS) or **Edit → Replace (VS Code style)** to open Find &amp; Replace.
- Press `F3` / `Shift+F3` to jump to the next / previous match.
</details>

<details>
<summary><strong>VS Code Theme</strong> (<code>vscode_theme</code>) — Ayu Dark, Ayu Mirage Dark, and Ayu Light themes.</summary>

Adds **Ayu Dark**, **Ayu Mirage Dark**, and **Ayu Light** syntax and UI themes to Thonny, including matching custom title bar colors on Windows 10/11.

**How to use in Thonny:**
- Open **Tools → Options → Theme &amp; Font**.
- Select **Ayu Dark**, **Ayu Mirage Dark**, or **Ayu Light** from **UI theme** and **Syntax theme**, then click **OK**.
</details>

<details>
<summary><strong>VS Code Multi-Cursor</strong> (<code>vscode_dup</code>) — Multi-cursor and column selection shortcuts.</summary>

Brings VS Code multi-cursor editing and box/column selection into Thonny.

**How to use in Thonny:**
- `Ctrl+D` (or **Edit → Add next occurrence**) — Select next matching occurrence
- `Ctrl+K` then `Ctrl+D` — Skip current occurrence and select the next one
- `Ctrl+Shift+L` — Select all occurrences
- `Alt+Shift+I` — Add cursors to the ends of all selected lines
- `Ctrl+Alt+Up` / `Ctrl+Alt+Down` — Add cursor above / below
- `Alt+Click` / `Alt+Drag` — Place additional cursors with the mouse
- `Shift+Alt+Click` / `Shift+Alt+Drag` — Column (box) selection
</details>

<details>
<summary><strong>VS Code Minimap</strong> (<code>minimap_vscode</code>) — Code minimap sidebar for quick navigation.</summary>

Displays a scrollable overview of your source code on the right side of the editor.

**How to use in Thonny:**
- Toggle visibility via **View → Minimap**.
- Click or drag on the minimap to scroll quickly.
- Hold `Ctrl+MouseWheel` to zoom, or right-click the minimap for **Zoom In**, **Zoom Out**, and **Reset Zoom**.
</details>

<details>
<summary><strong>VS Code Terminal</strong> (<code>shell-vscode</code>) — Integrated terminal view <em>(CPython 3.14 x64)</em>.</summary>

Embeds an interactive terminal panel inside Thonny powered by `pyte`, `pywinpty`, and `wcwidth`.

**How to use in Thonny:**
- Open **View → Terminal** to show the integrated terminal at the bottom of Thonny.
</details>

<details>
<summary><strong>Clear Shell</strong> (<code>clear_shell</code>) — Support <code>cls</code> / <code>clear</code> ANSI codes in Thonny Shell.</summary>

Automatically clears Thonny's Shell output when a running Python script outputs `cls` (`\x0c`) or ANSI clear sequences (`\x1b[2J`, `\x1b[3J`).

**How to use in Thonny:**
- Works automatically when running scripts that call `os.system("cls")`, `os.system("clear")`, or print ANSI clear codes.
</details>

<details>
<summary><strong>Auto Save</strong> (<code>autosave</code>) — Real-time Auto Save &amp; Recovery Save.</summary>

Automatically saves modified files in real time (150 ms debounce + 5 s interval) and includes **Recovery Save** to back up unsaved/untitled buffers to `~/.thonny_recovery` and restore them on startup.

**How to use in Thonny:**
- Toggle Auto Save via **Tools → Autosave**.
- Manage the recovery folder via **Tools → Set Recovery Folder...** and **Tools → Open Recovery Folder**.
</details>

<details>
<summary><strong>Discord RPC</strong> (<code>discord_rpc</code>) — Discord Rich Presence integration for Thonny.</summary>

Displays your active Thonny coding activity on your Discord profile using `pypresence`.

**How to use in Thonny:**
- Toggle via **Tools → Discord Rich Presence**, or reconnect via **Tools → Reconnect Discord Rich Presence**.
- Customize settings under **Tools → Options → Discord RPC**.
</details>

<details>
<summary><strong>Drag and Drop</strong> (<code>drag-and-drop</code>) — Drag-and-drop file support.</summary>

Allows opening files in Thonny by dragging them from your file explorer directly into the editor window (powered by `tkinterdnd2`).

**How to use in Thonny:**
- Drag any file from File Explorer / Finder and drop it onto Thonny to open it.
- Check plugin status via **Tools → Status Drag &amp; Drop**.
</details>

<details>
<summary><strong>Realtime Linter</strong> (<code>thonny_linter</code>) — Live Python syntax checking.</summary>

Continuously parses your Python code as you type (500 ms debounce using `ast.parse`) and underlines syntax errors in red.

**How to use in Thonny:**
- Works automatically while editing `.py` files once installed.
</details>

<details>
<summary><strong>CodeSnap</strong> (<code>codesnap</code>) — Create clean, shareable screenshots of your code snippets.</summary>

Renders selected code from either the **Editor** or **Thonny Shell** into styled, high-resolution images.

**How to use in Thonny:**
- Select code in the Editor or Shell (or leave unselected to capture the whole file / last 35 lines of Shell).
- Press `Shift+Alt+S` or `Alt+S` (or open **Tools → CodeSnap Studio...**) to launch the preview.
- Inside CodeSnap Studio: press `Ctrl+C` to copy to clipboard, `Ctrl+S` to save as PNG, or `Esc` to close.
</details>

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
