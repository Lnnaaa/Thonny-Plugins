"""UI for Lana's Plugins: live enable/disable and per-plugin configuration."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from thonny import get_workbench
from thonny.config_ui import ConfigurationPage

from .registry import PLUGINS, is_enabled, set_enabled


def _build_plugin_controls(parent: tk.Widget, plugin_id: str) -> None:
    """Build inline configuration widgets for plugins that expose settings."""
    wb = get_workbench()

    if plugin_id == "minimap_vscode":
        row = ttk.Frame(parent)
        row.pack(fill="x", padx=(24, 0), pady=(2, 4))

        render_var = tk.BooleanVar(value=bool(wb.get_option("minimap.render_characters")))
        hover_var = tk.BooleanVar(value=bool(wb.get_option("minimap.hover_only")))
        zoom_var = tk.DoubleVar(value=float(wb.get_option("minimap.zoom") or 2.0))

        def _on_render():
            wb.set_option("minimap.render_characters", render_var.get())

        def _on_hover():
            wb.set_option("minimap.hover_only", hover_var.get())

        def _on_zoom(*_):
            try:
                wb.set_option("minimap.zoom", round(float(zoom_var.get()), 1))
            except Exception:
                pass

        ttk.Checkbutton(row, text="Render Characters", variable=render_var, command=_on_render).pack(side="left", padx=(0, 10))
        ttk.Checkbutton(row, text="Hover Only", variable=hover_var, command=_on_hover).pack(side="left", padx=(0, 10))
        ttk.Label(row, text="Zoom:").pack(side="left", padx=(0, 4))
        spin = ttk.Spinbox(row, from_=0.5, to=5.0, increment=0.5, width=5, textvariable=zoom_var, command=_on_zoom)
        spin.pack(side="left")
        spin.bind("<Return>", _on_zoom)

    elif plugin_id == "discord_rpc":
        row = ttk.Frame(parent)
        row.pack(fill="x", padx=(24, 0), pady=(2, 4))

        def _reconnect():
            try:
                from suite.plugins.discord_rpc.controller import get_controller
                ctrl = get_controller()
                if ctrl is not None:
                    ctrl.reconnect()
            except Exception as e:
                print("Discord RPC reconnect error:", e)

        def _open_options():
            try:
                wb.show_options("discord_rpc")
            except Exception:
                pass

        ttk.Button(row, text="Reconnect Discord", command=_reconnect).pack(side="left", padx=(0, 8))
        ttk.Button(row, text="Discord Settings...", command=_open_options).pack(side="left")

    elif plugin_id == "shell_vscode":
        row = ttk.Frame(parent)
        row.pack(fill="x", padx=(24, 0), pady=(2, 4))

        def _open_terminal():
            try:
                wb.show_view("TerminalView")
            except Exception as e:
                print("TerminalView error:", e)

        ttk.Button(row, text="Buka Terminal", command=_open_terminal).pack(side="left")


class LanaPluginsPanel(ttk.Frame):
    """Scrollable panel listing all Lana's Plugins with live toggles & settings."""

    def __init__(self, master: tk.Widget) -> None:
        super().__init__(master)
        self._vars: dict[str, tk.BooleanVar] = {}
        self._build_ui()

    def _build_ui(self) -> None:
        header = ttk.Frame(self)
        header.pack(fill="x", padx=12, pady=(10, 6))
        ttk.Label(
            header,
            text="Lana's Plugins",
            font=("TkDefaultFont", 12, "bold"),
        ).pack(anchor="w")
        ttk.Label(
            header,
            text="Aktifkan/matikan plugin atau ubah pengaturan secara langsung tanpa restart Thonny.",
        ).pack(anchor="w", pady=(2, 0))

        container = ttk.Frame(self)
        container.pack(fill="both", expand=True, padx=12, pady=6)

        canvas = tk.Canvas(container, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        inner = ttk.Frame(canvas)

        inner.bind(
            "<Configure>",
            lambda _e: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        win_id = canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.bind(
            "<Configure>",
            lambda e: canvas.itemconfigure(win_id, width=e.width),
        )
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind("<Enter>", lambda _e: canvas.bind_all("<MouseWheel>", _on_mousewheel))
        canvas.bind("<Leave>", lambda _e: canvas.unbind_all("<MouseWheel>"))

        for entry in PLUGINS:
            card = ttk.LabelFrame(inner, text=entry.name, padding=(10, 6))
            card.pack(fill="x", pady=4, padx=2)

            top = ttk.Frame(card)
            top.pack(fill="x")

            var = tk.BooleanVar(value=is_enabled(entry.plugin_id))
            self._vars[entry.plugin_id] = var

            def _make_toggle(pid: str, v: tk.BooleanVar):
                return lambda: set_enabled(pid, v.get())

            chk = ttk.Checkbutton(
                top,
                text="Aktif",
                variable=var,
                command=_make_toggle(entry.plugin_id, var),
            )
            chk.pack(side="right")

            ttk.Label(top, text=entry.description, wraplength=420, justify="left").pack(
                side="left", fill="x", expand=True
            )

            _build_plugin_controls(card, entry.plugin_id)

        footer = ttk.Frame(self)
        footer.pack(fill="x", padx=12, pady=(4, 10))
        ttk.Button(footer, text="Aktifkan Semua", command=lambda: self._set_all(True)).pack(side="left", padx=(0, 6))
        ttk.Button(footer, text="Matikan Semua", command=lambda: self._set_all(False)).pack(side="left")

    def _set_all(self, state: bool) -> None:
        for pid, var in self._vars.items():
            var.set(state)
            set_enabled(pid, state)


class LanaPluginsDialog(tk.Toplevel):
    """Standalone dialog for Lana's Plugins (Tools -> Lana's Plugins...)."""

    def __init__(self, master: tk.Widget) -> None:
        super().__init__(master)
        self.title("Lana's Plugins")
        self.geometry("580x540")
        self.minsize(480, 400)
        self.transient(master)

        panel = LanaPluginsPanel(self)
        panel.pack(fill="both", expand=True)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill="x", padx=12, pady=(0, 10))
        ttk.Button(btn_frame, text="Tutup", command=self.destroy).pack(side="right")


class LanaPluginsConfigPage(ConfigurationPage):
    """Thonny Options page for Lana's Plugins."""

    def __init__(self, master: tk.Widget) -> None:
        super().__init__(master)
        panel = LanaPluginsPanel(self)
        panel.pack(fill="both", expand=True)

    def apply(self) -> None:
        # Changes are applied live as soon as controls are toggled.
        pass
