"""Konstanta statis plugin. Modul ini tidak bergantung pada Thonny maupun Tk."""

from __future__ import annotations

from typing import Final, Mapping

# Application ID aplikasi Discord "Thonny" milik pengguna (nama "Playing ..." mengikuti aplikasi ini).
CLIENT_ID: Final[str] = "1554458949879730226"

APP_NAME: Final[str] = "Thonny"

# Discord hanya menerima key aset milik aplikasi atau URL HTTPS publik.
THONNY_ICON_URL: Final[str] = (
    "https://raw.githubusercontent.com/thonny/thonny/master/packaging/icons/thonny-128x128.png"
)

# Gambar diambil lewat URL publik karena aplikasi ini tidak punya aset unggahan.
# Kosongkan ICON_BASE_URL jika kelak mengunggah aset sendiri (key dipakai apa adanya).
ICON_BASE_URL: Final[str] = (
    "https://raw.githubusercontent.com/iCrawl/discord-vscode/master/assets/icons/"
)
ICON_EXTENSION: Final[str] = ".png"

IDLE_IMAGE_KEY: Final[str] = "idle-vscode"
DEFAULT_IMAGE_KEY: Final[str] = "text"
UNTITLED_IMAGE_KEY: Final[str] = "python"
UNTITLED_FILE_NAME: Final[str] = "Untitled"

FAKE_EMPTY: Final[str] = "\u200b\u200b"
MIN_FIELD_LENGTH: Final[int] = 2
MAX_FIELD_LENGTH: Final[int] = 128

FILE_SIZE_UNITS: Final[tuple[str, ...]] = (" bytes", "KB", "MB", "GB", "TB")

# Batas update Rich Presence menurut dokumentasi pypresence: 1 per 15 detik.
MIN_UPDATE_INTERVAL_SECONDS: Final[float] = 15.0
RECONNECT_DELAY_SECONDS: Final[float] = 30.0

OPTION_PREFIX: Final[str] = "discord_rpc."

# Hanya key yang terverifikasi ada di aset aplikasi iCrawl (assets/icons).
EXTENSION_IMAGE_KEYS: Final[Mapping[str, str]] = {
    ".py": "python",
    ".pyw": "python",
    ".pyi": "python",
    ".pyx": "cython",
    ".ipynb": "jupyter",
    ".md": "markdown",
    ".txt": "text",
    ".json": "json",
    ".toml": "toml",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".xml": "xml",
    ".ini": "manifest",
    ".cfg": "manifest",
    ".html": "html",
    ".htm": "html",
    ".css": "css",
    ".js": "js",
    ".jsx": "jsx",
    ".ts": "ts",
    ".tsx": "tsx",
    ".sh": "shell",
    ".bat": "bat",
    ".sql": "sql",
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".hpp": "cpp",
    ".cs": "csharp",
    ".java": "java",
    ".lua": "lua",
    ".rs": "rust",
    ".go": "go",
    ".ino": "arduino",
}
