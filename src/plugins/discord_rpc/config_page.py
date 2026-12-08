"""Halaman Tools > Options > Discord RPC."""

from __future__ import annotations

from tkinter import ttk

from thonny.config_ui import ConfigurationPage

from .constants import OPTION_PREFIX
from .controller import get_controller

_TEXT_OPTIONS = (
    ("details_editing", "Details (editing)"),
    ("lower_details_editing", "Lower details (editing)"),
    ("details_running", "Details (running)"),
    ("lower_details_running", "Lower details (running)"),
    ("details_debugging", "Details (debugging)"),
    ("lower_details_debugging", "Lower details (debugging)"),
    ("details_idling", "Details (idling)"),
    ("large_image", "Large image text"),
    ("small_image", "Small image text"),
)


class DiscordConfigurationPage(ConfigurationPage):
    def __init__(self, master) -> None:
        super().__init__(master)
        self.add_checkbox(OPTION_PREFIX + "enabled", "Enable Discord Rich Presence", row=0, columnspan=2)
        self.add_checkbox(OPTION_PREFIX + "remove_timestamp", "Hide elapsed time", row=1, columnspan=2)
        self.add_checkbox(OPTION_PREFIX + "remove_details", "Hide details line", row=2, columnspan=2)
        self.add_checkbox(
            OPTION_PREFIX + "remove_lower_details", "Hide lower details line", row=3, columnspan=2
        )

        ttk.Label(self, text="Idle timeout in seconds (0 = never)").grid(
            row=4, column=0, sticky="w", pady=(10, 0)
        )
        self.add_entry(OPTION_PREFIX + "idle_timeout", row=4, column=1, pady=(10, 0), padx=10, width=8)

        for index, (name, label) in enumerate(_TEXT_OPTIONS, start=5):
            ttk.Label(self, text=label).grid(row=index, column=0, sticky="w", pady=(4, 0))
            self.add_entry(OPTION_PREFIX + name, row=index, column=1, pady=(4, 0), padx=10, width=42)

        hint = (
            "Placeholders: {file_name} {dir_name} {workspace} {lang} {Lang} {LANG} "
            "{current_line} {current_column} {total_lines} {file_size} {app_name} {empty}"
        )
        ttk.Label(self, text=hint, wraplength=520, justify="left").grid(
            row=5 + len(_TEXT_OPTIONS), column=0, columnspan=2, sticky="w", pady=(12, 0)
        )
        self.columnconfigure(1, weight=1)

    def apply(self) -> None:
        controller = get_controller()
        if controller is not None:
            controller.reload_settings()
