"""Pengaturan plugin beserta nilai default. Tanpa dependensi Thonny/Tk."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Final, Mapping

DEFAULTS: Final[Mapping[str, Any]] = {
    "enabled": True,
    "idle_timeout": 0,
    "remove_details": False,
    "remove_lower_details": False,
    "remove_timestamp": False,
    "details_idling": "Idling",
    "details_editing": "Editing {file_name}",
    "details_running": "Running {file_name}",
    "details_debugging": "Debugging {file_name}",
    "lower_details_editing": "Workspace: {workspace}",
    "lower_details_running": "Workspace: {workspace}",
    "lower_details_debugging": "Debugging: {workspace}",
    "lower_details_no_workspace": "No workspace",
    "large_image": "{app_name}",
    "large_image_idling": "Idling",
    "small_image": "Editing a {LANG} file",
}

_TEMPLATE_FIELDS: Final[tuple[str, ...]] = (
    "details_idling",
    "details_editing",
    "details_running",
    "details_debugging",
    "lower_details_editing",
    "lower_details_running",
    "lower_details_debugging",
    "large_image",
    "small_image",
)


def _as_bool(value: Any, default: bool) -> bool:
    return value if isinstance(value, bool) else default


def _as_str(value: Any, default: str) -> str:
    return value if isinstance(value, str) else default


def _as_non_negative_int(value: Any, default: int) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError):
        return default
    return number if number >= 0 else default


@dataclass(frozen=True)
class PresenceSettings:
    enabled: bool
    idle_timeout: int
    remove_details: bool
    remove_lower_details: bool
    remove_timestamp: bool
    details_idling: str
    details_editing: str
    details_running: str
    details_debugging: str
    lower_details_editing: str
    lower_details_running: str
    lower_details_debugging: str
    lower_details_no_workspace: str
    large_image: str
    large_image_idling: str
    small_image: str

    @classmethod
    def from_getter(cls, get_value: Callable[[str], Any]) -> "PresenceSettings":
        """Bangun pengaturan dari getter nama->nilai; nilai tak valid jatuh ke default."""

        def read(name: str) -> Any:
            try:
                return get_value(name)
            except Exception:  # option store pihak ketiga: jangan sampai menjatuhkan plugin
                return DEFAULTS[name]

        values: dict[str, Any] = {}
        for name, default in DEFAULTS.items():
            raw = read(name)
            if isinstance(default, bool):
                values[name] = _as_bool(raw, default)
            elif isinstance(default, int):
                values[name] = _as_non_negative_int(raw, default)
            else:
                values[name] = _as_str(raw, default)
        return cls(**values)

    @property
    def uses_file_size(self) -> bool:
        """True jika ada template yang memakai {file_size} (agar ukuran hanya dihitung bila perlu)."""
        return any("{file_size}" in getattr(self, name) for name in _TEMPLATE_FIELDS)
