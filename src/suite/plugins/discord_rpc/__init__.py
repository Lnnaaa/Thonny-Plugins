"""Thonny plugin: Discord Rich Presence (port dari discord-vscode)."""

from __future__ import annotations

import logging

from thonny import get_workbench

from .constants import OPTION_PREFIX
from .settings import DEFAULTS

logger = logging.getLogger(__name__)


def _reconnect() -> None:
    from .controller import get_controller

    controller = get_controller()
    if controller is not None:
        controller.reconnect()


def _install(_event=None) -> None:
    from .controller import DiscordPresenceController, set_controller

    workbench = get_workbench()
    controller = DiscordPresenceController(workbench)
    set_controller(controller)
    controller.install()


def load_plugin() -> None:
    workbench = get_workbench()
    for name, default in DEFAULTS.items():
        workbench.set_default(OPTION_PREFIX + name, default)

    from .config_page import DiscordConfigurationPage

    workbench.add_configuration_page("discord_rpc", "Discord RPC", DiscordConfigurationPage, 90)
    # Pola Autosave: toggle hanya mengubah option; controller yang menyinkronkan statusnya.
    workbench.add_command(
        command_id="discord_rpc_toggle",
        menu_name="tools",
        command_label="Discord Rich Presence",
        handler=None,
        flag_name=OPTION_PREFIX + "enabled",
        group=120,
    )
    workbench.add_command(
        command_id="discord_rpc_reconnect",
        menu_name="tools",
        command_label="Reconnect Discord Rich Presence",
        handler=_reconnect,
        group=120,
    )
    # Editor notebook baru dibuat setelah plugin dimuat, jadi pasang hook saat WorkbenchReady.
    workbench.bind("WorkbenchReady", _install, True)