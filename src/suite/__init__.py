"""Lana's Plugins: unified package combining all Lana's Thonny plugins with live control panel."""

from __future__ import annotations

import importlib
import sys

from thonny import get_workbench

from .registry import init_defaults
from .ui import LanaPluginsConfigPage, LanaPluginsDialog

_dialog: LanaPluginsDialog | None = None

_SUBPLUGINS = [
    "vscode_editing",
    "vscode_find",
    "vscode_dup",
    "minimap_vscode",
    "thonny_linter",
    "autosave",
    "codesnap",
    "drag_and_drop",
    "discord_rpc",
    "shell_vscode",
    "vscode_theme",
]


def _open_dialog() -> None:
    global _dialog
    wb = get_workbench()
    if _dialog is not None and _dialog.winfo_exists():
        _dialog.lift()
        _dialog.focus_force()
        return
    _dialog = LanaPluginsDialog(wb)


def _load_subplugins() -> None:
    for name in _SUBPLUGINS:
        if name == "shell_vscode" and not (sys.platform == "win32" and sys.version_info[:2] == (3, 14)):
            continue
        try:
            mod = importlib.import_module(f".plugins.{name}", package=__package__)
            load_fn = getattr(mod, "load_plugin", None)
            if callable(load_fn):
                load_fn()
        except Exception as e:
            print(f"lana_plugins: failed to load {name}: {e}")


def load_plugin() -> None:
    init_defaults()
    wb = get_workbench()
    wb.add_configuration_page("lana_plugins", "Lana's Plugins", LanaPluginsConfigPage, 85)
    wb.add_command(
        command_id="open_lana_plugins",
        menu_name="tools",
        command_label="Lana's Plugins...",
        handler=_open_dialog,
        group=90,
    )
    _load_subplugins()
