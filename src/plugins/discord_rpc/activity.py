"""Pembuat payload Rich Presence (port dari activity.ts). Tanpa dependensi Thonny/Tk."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from enum import Enum
from typing import Mapping, Optional

from .constants import (
    APP_NAME,
    DEFAULT_IMAGE_KEY,
    EXTENSION_IMAGE_KEYS,
    FAKE_EMPTY,
    FILE_SIZE_UNITS,
    ICON_BASE_URL,
    ICON_EXTENSION,
    IDLE_IMAGE_KEY,
    MAX_FIELD_LENGTH,
    MIN_FIELD_LENGTH,
    THONNY_ICON_URL,
    UNTITLED_FILE_NAME,
    UNTITLED_IMAGE_KEY,
)
from .settings import PresenceSettings

_PLACEHOLDER = re.compile(r"\{(\w+)\}")


class Phase(Enum):
    IDLE = "idle"
    EDITING = "editing"
    RUNNING = "running"
    DEBUGGING = "debugging"


@dataclass(frozen=True)
class EditorSnapshot:
    file_path: Optional[str]
    current_line: int
    current_column: int
    total_lines: int
    file_size_bytes: int

    @property
    def file_name(self) -> str:
        return os.path.basename(self.file_path) if self.file_path else UNTITLED_FILE_NAME


def resolve_image_key(file_path: Optional[str]) -> str:
    """Key ikon bahasa dari ekstensi; file tanpa nama dianggap Python (default editor Thonny)."""
    if not file_path:
        return UNTITLED_IMAGE_KEY
    extension = os.path.splitext(file_path)[1].lower()
    return EXTENSION_IMAGE_KEYS.get(extension, DEFAULT_IMAGE_KEY)


def image_reference(image_key: str) -> str:
    """Nilai untuk large_image: URL publik bila ICON_BASE_URL diisi, selain itu key aset apa adanya."""
    return f"{ICON_BASE_URL}{image_key}{ICON_EXTENSION}" if ICON_BASE_URL else image_key


def format_file_size(size_bytes: int) -> str:
    """Format ukuran dengan pembagi 1000, sama seperti ekstensi VSCode."""
    size = float(max(size_bytes, 0))
    unit_index = 0
    while size > 1_000 and unit_index < len(FILE_SIZE_UNITS) - 1:
        size /= 1_000
        unit_index += 1
    if unit_index == 0:
        return f"{int(size)}{FILE_SIZE_UNITS[0]}"
    return f"{size:.2f}{FILE_SIZE_UNITS[unit_index]}"


def render_template(template: str, values: Mapping[str, str]) -> str:
    """Ganti seluruh {kunci} dalam satu pass; kunci tak dikenal dibiarkan apa adanya."""
    return _PLACEHOLDER.sub(lambda match: values.get(match.group(1), match.group(0)), template)


def clamp_field(text: str) -> Optional[str]:
    """Discord mensyaratkan 2..128 karakter; string kosong berarti field dihilangkan."""
    if not text:
        return None
    return text.ljust(MIN_FIELD_LENGTH, "\u200b")[:MAX_FIELD_LENGTH]


def _template_values(
    snapshot: Optional[EditorSnapshot], settings: PresenceSettings
) -> dict[str, str]:
    values: dict[str, str] = {"app_name": APP_NAME, "empty": FAKE_EMPTY}
    if snapshot is None:
        return values

    if snapshot.file_path:
        directory = os.path.dirname(os.path.abspath(snapshot.file_path))
        directory_name = os.path.basename(directory) or settings.lower_details_no_workspace
    else:
        directory_name = settings.lower_details_no_workspace

    language = resolve_image_key(snapshot.file_path)
    values.update(
        {
            "file_name": snapshot.file_name,
            "dir_name": directory_name,
            "workspace": directory_name,
            "lang": language.lower(),
            "Lang": language.capitalize(),
            "LANG": language.upper(),
            "total_lines": f"{snapshot.total_lines:,}",
            "current_line": f"{snapshot.current_line:,}",
            "current_column": f"{snapshot.current_column:,}",
            "file_size": format_file_size(snapshot.file_size_bytes),
        }
    )
    return values

def build_activity(
    snapshot: Optional[EditorSnapshot],
    phase: Phase,
    settings: PresenceSettings,
    start_timestamp: Optional[int],
) -> dict[str, object]:
    """Bangun kwargs untuk ``Presence.update``; field bernilai None tidak disertakan."""
    idle = snapshot is None or phase is Phase.IDLE
    values = _template_values(None if idle else snapshot, settings)

    if idle:
        details_template, state_template = settings.details_idling, ""
        file_image, small_text = IDLE_IMAGE_KEY, settings.large_image_idling
    else:
        assert snapshot is not None  # dipersempit oleh `idle`
        details_template, state_template = {
            Phase.EDITING: (settings.details_editing, settings.lower_details_editing),
            Phase.RUNNING: (settings.details_running, settings.lower_details_running),
            Phase.DEBUGGING: (settings.details_debugging, settings.lower_details_debugging),
        }[phase]
        file_image = resolve_image_key(snapshot.file_path)
        small_text = render_template(settings.small_image, values)

    fields: dict[str, Optional[object]] = {
        "details": None
        if settings.remove_details
        else clamp_field(render_template(details_template, values)),
        "state": None
        if settings.remove_lower_details
        else clamp_field(render_template(state_template, values)),
        "start": None if settings.remove_timestamp else start_timestamp,
        # Besar = logo Thonny
        "large_image": THONNY_ICON_URL,
        "large_text": clamp_field(render_template(settings.large_image, values)),
        # Kecil = ikon bahasa/file
        "small_image": image_reference(file_image),
        "small_text": clamp_field(small_text),
    }
    return {key: value for key, value in fields.items() if value is not None}
