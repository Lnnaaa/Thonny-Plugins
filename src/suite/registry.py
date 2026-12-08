"""Central registry and live enable/disable state for Lana's Plugins."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List, Optional

from thonny import get_workbench


@dataclass
class PluginEntry:
    plugin_id: str
    name: str
    description: str
    option_name: str
    default_enabled: bool = True


PLUGINS: List[PluginEntry] = [
    PluginEntry(
        "vscode_editing",
        "VS Code Editing",
        "Shortcut editing ala VS Code (Ctrl+/, Alt+Up/Down, Ctrl+Shift+K, dll).",
        "lana_plugins.vscode_editing.enabled",
        True,
    ),
    PluginEntry(
        "vscode_find",
        "VS Code Find & Replace",
        "Panel Find & Replace modern ala VS Code (Ctrl+F / Ctrl+H).",
        "lana_plugins.vscode_find.enabled",
        True,
    ),
    PluginEntry(
        "vscode_dup",
        "VS Code Multi-Cursor",
        "Multi-cursor ala VS Code (Ctrl+D, Alt+Click, Ctrl+Alt+Up/Down).",
        "lana_plugins.vscode_dup.enabled",
        True,
    ),
    PluginEntry(
        "minimap_vscode",
        "VS Code Minimap",
        "Minimap kode di sisi kanan editor.",
        "view.show_minimap",
        True,
    ),
    PluginEntry(
        "thonny_linter",
        "Thonny Realtime Linter",
        "Pengecekan error & warning Python secara realtime.",
        "lana_plugins.thonny_linter.enabled",
        True,
    ),
    PluginEntry(
        "autosave",
        "Auto Save",
        "Simpan file yang dimodifikasi otomatis setiap 5 detik.",
        "autosave.enabled",
        False,
    ),
    PluginEntry(
        "codesnap",
        "CodeSnap",
        "Ambil screenshot kode dengan tema & highlight.",
        "lana_plugins.codesnap.enabled",
        True,
    ),
    PluginEntry(
        "drag_and_drop",
        "Drag and Drop",
        "Seret file/folder langsung ke editor Thonny.",
        "lana_plugins.drag_and_drop.enabled",
        True,
    ),
    PluginEntry(
        "discord_rpc",
        "Discord Rich Presence",
        "Tampilkan aktivitas ngoding Thonny di Discord.",
        "discord_rpc.enabled",
        True,
    ),
    PluginEntry(
        "shell_vscode",
        "VS Code Terminal",
        "Terminal terintegrasi di dalam Thonny.",
        "lana_plugins.shell_vscode.enabled",
        True,
    ),
    PluginEntry(
        "vscode_theme",
        "VS Code Theme",
        "Tema warna & sintaks ala VS Code.",
        "lana_plugins.vscode_theme.enabled",
        True,
    ),
]

_BY_ID: Dict[str, PluginEntry] = {p.plugin_id: p for p in PLUGINS}
_ON_TOGGLE_CALLBACKS: Dict[str, List[Callable[[bool], None]]] = {}


def init_defaults() -> None:
    wb = get_workbench()
    for p in PLUGINS:
        wb.set_default(p.option_name, p.default_enabled)


def is_enabled(plugin_id: str) -> bool:
    entry = _BY_ID.get(plugin_id)
    if entry is None:
        return True
    try:
        return bool(get_workbench().get_option(entry.option_name))
    except Exception:
        return entry.default_enabled


def set_enabled(plugin_id: str, value: bool) -> None:
    entry = _BY_ID.get(plugin_id)
    if entry is None:
        return
    wb = get_workbench()
    wb.set_option(entry.option_name, bool(value))
    for cb in _ON_TOGGLE_CALLBACKS.get(plugin_id, []):
        try:
            cb(bool(value))
        except Exception as e:
            print(f"lana_plugins toggle callback error ({plugin_id}): {e}")


def register_toggle_callback(plugin_id: str, cb: Callable[[bool], None]) -> None:
    _ON_TOGGLE_CALLBACKS.setdefault(plugin_id, []).append(cb)
