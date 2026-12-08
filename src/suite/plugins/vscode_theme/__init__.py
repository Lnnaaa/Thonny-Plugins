# thonny_ayu_themes.py
# -*- coding: utf-8 -*-
"""
Plugin Thonny: Ayu Themes
Warna dari vscode-ayu. Semua alpha (#RRGGBBAA) di-blend ke solid
karena tkinter tidak mendukung 8-digit hex color.
"""

import sys

from thonny import get_workbench
from thonny.plugins.clean_ui_themes import clean


def _blend(fg_hex: str, bg_hex: str, alpha: float) -> str:
    """Blend warna fg ke bg dengan alpha (0.0–1.0), return '#RRGGBB'."""
    def h(s, i): return int(s[i:i+2], 16)
    r = int(h(bg_hex, 1) + (h(fg_hex, 1) - h(bg_hex, 1)) * alpha)
    g = int(h(bg_hex, 3) + (h(fg_hex, 3) - h(bg_hex, 3)) * alpha)
    b = int(h(bg_hex, 5) + (h(fg_hex, 5) - h(bg_hex, 5)) * alpha)
    return f"#{r:02x}{g:02x}{b:02x}"


# Semua warna alpha dari vscode-ayu yang perlu di-blend:
#
# DARK (bg editor #10141c, bg sidebar #0d1017):
#   editorLineNumber.foreground  = #5a6378a6  → blend(#5a6378, #10141c, 0.65) = #3a3f51
#   editorLineNumber.activeFg    = #5a6378    → #5a6378 (sudah solid)
#   list.activeSelectionBg       = #47526640  → blend(#475266, #0d1017, 0.25) = #1a1e26
#   list.hoverBg                 = #47526640  → #1a1e26
#   tree.indentGuide             = #5a6378a1  → blend(#5a6378, #0d1017, 0.63) = #3a3e4f
#   editor.selectionBackground   = #3388ff40  → blend(#3388ff, #10141c, 0.25) = #1b2e4d
#
# MIRAGE (bg editor #242936, bg sidebar #1f2430):
#   editorLineNumber.foreground  = #707a8c80  → blend(#707a8c, #242936, 0.50) = #4a5261
#   list.activeSelectionBg       = #63759926  → blend(#637599, #1f2430, 0.15) = #2a303e
#   list.hoverBg                 = #63759926  → #2a303e
#   tree.indentGuide             = #707a8c70  → blend(#707a8c, #1f2430, 0.44) = #48526a
#   editor.selectionBackground   = #409fff40  → blend(#409fff, #242936, 0.25) = #33394b
#
# LIGHT (bg editor #fcfcfc, bg sidebar #f8f9fa):
#   editorLineNumber.foreground  = #828e9f66  → blend(#828e9f, #fcfcfc, 0.40) = #ced2d9
#   list.activeSelectionBg       = #6b7d8f24  → blend(#6b7d8f, #f8f9fa, 0.14) = #eceef1
#   list.hoverBg                 = #6b7d8f24  → #eceef1
#   tree.indentGuide             = #828e9f59  → blend(#828e9f, #f8f9fa, 0.35) = #d0d5db
#   editor.selectionBackground   = #035bd626  → blend(#035bd6, #fcfcfc, 0.15) = #d8e4f8


AYU_SYNTAX_THEMES = {
    # ═══════════════════════════════════════════════
    #  AYU DARK
    # ═══════════════════════════════════════════════
    "Ayu Dark": ("Default Dark", {
        "TEXT": {
            "foreground":       "#bfbdb6",
            "background":       "#10141c",
            "insertbackground": "#e6b450",
        },
        "GUTTER": {
            # #5a6378a6 blended to #10141c → #3a3f51
            "foreground": "#3a3f51",
            "background": "#10141c",
        },
        # #161a24 — solid, aman
        "current_line":   {"background": "#161a24"},
        # #3388ff40 blended to #10141c → #1b2e4d
        "sel":            {"foreground": "#bfbdb6", "background": "#1b2e4d"},

        "keyword":        {"foreground": "#ff8f40", "font": "EditorFont"},
        "builtin":        {"foreground": "#f07178"},
        "number":         {"foreground": "#d2a6ff"},
        "string":         {"foreground": "#aad94c"},
        "string3":        {"foreground": "#aad94c"},
        "open_string":    {"foreground": "#aad94c",  "background": "#1e1a12"},
        "open_string3":   {"foreground": "#aad94c",  "background": "#1e1a12"},
        "comment":        {"foreground": "#5a6673",  "font": "ItalicEditorFont"},

        "definition":          {"foreground": "#ffb454", "font": "EditorFont"},
        "function_definition": {"foreground": "#ffb454"},
        "class_definition":    {"foreground": "#59c2ff"},
        "function_call":       {"foreground": "#ffb454"},
        "method_call":         {"foreground": "#ffb454"},

        "welcome":   {"foreground": "#5a6673"},
        "magic":     {"foreground": "#5a6673"},
        "prompt":    {"foreground": "#e6b450"},
        "stdin":     {"foreground": "#95e6cb"},
        "stdout":    {"foreground": "#bfbdb6"},
        "stderr":    {"foreground": "#d95757"},
        "value":     {"foreground": "#d2a6ff"},
        "hyperlink": {"foreground": "#39bae6"},

        "surrounding_parens": {"foreground": "#e6b450"},
        # #47526640 blended to #0d1017 → #1a1e26
        "matched_name":   {"background": "#1a1e26"},
        "found":          {"background": "#2e2b1f"},
        "current_found":  {"foreground": "#bfbdb6", "background": "#524a25"},
    }),

    # ═══════════════════════════════════════════════
    #  AYU MIRAGE DARK
    # ═══════════════════════════════════════════════
    "Ayu Mirage Dark": ("Default Dark", {
        "TEXT": {
            "foreground":       "#cccac2",
            "background":       "#242936",
            "insertbackground": "#ffcc66",
        },
        "GUTTER": {
            # #707a8c80 blended to #242936 → #4a5261
            "foreground": "#4a5261",
            "background": "#242936",
        },
        # #1a1f29 — solid
        "current_line":   {"background": "#1a1f29"},
        # #409fff40 blended to #242936 → #33394b
        "sel":            {"foreground": "#cccac2", "background": "#33394b"},

        "keyword":        {"foreground": "#ffa659", "font": "EditorFont"},
        "builtin":        {"foreground": "#f28779"},
        "number":         {"foreground": "#dfbfff"},
        "string":         {"foreground": "#d5ff80"},
        "string3":        {"foreground": "#d5ff80"},
        "open_string":    {"foreground": "#d5ff80",  "background": "#23271f"},
        "open_string3":   {"foreground": "#d5ff80",  "background": "#23271f"},
        "comment":        {"foreground": "#6e7c8f",  "font": "ItalicEditorFont"},

        "definition":          {"foreground": "#ffcd66", "font": "EditorFont"},
        "function_definition": {"foreground": "#ffcd66"},
        "class_definition":    {"foreground": "#73d0ff"},
        "function_call":       {"foreground": "#ffcd66"},
        "method_call":         {"foreground": "#ffcd66"},

        "welcome":   {"foreground": "#6e7c8f"},
        "magic":     {"foreground": "#6e7c8f"},
        "prompt":    {"foreground": "#ffcc66"},
        "stdin":     {"foreground": "#95e6cb"},
        "stdout":    {"foreground": "#cccac2"},
        "stderr":    {"foreground": "#ff6666"},
        "value":     {"foreground": "#dfbfff"},
        "hyperlink": {"foreground": "#5ccfe6"},

        "surrounding_parens": {"foreground": "#ffcc66"},
        # #63759926 blended to #1f2430 → #2a303e
        "matched_name":   {"background": "#2a303e"},
        "found":          {"background": "#363026"},
        "current_found":  {"foreground": "#cccac2", "background": "#5c4f28"},
    }),

    # ═══════════════════════════════════════════════
    #  AYU LIGHT
    # ═══════════════════════════════════════════════
    "Ayu Light": ("Default Light", {
        "TEXT": {
            "foreground":       "#5c6166",
            "background":       "#fcfcfc",
            "insertbackground": "#f29718",
        },
        "GUTTER": {
            # #828e9f66 blended to #fcfcfc → #ced2d9
            "foreground": "#ced2d9",
            "background": "#fcfcfc",
        },
        # #828e9f1a blended to #fcfcfc → #f3f4f6
        "current_line":   {"background": "#f3f4f6"},
        # #035bd626 blended to #fcfcfc → #d8e4f8
        "sel":            {"foreground": "#5c6166", "background": "#d8e4f8"},

        "keyword":        {"foreground": "#fa8532", "font": "EditorFont"},
        "builtin":        {"foreground": "#f07171"},
        "number":         {"foreground": "#a37acc"},
        "string":         {"foreground": "#86b300"},
        "string3":        {"foreground": "#86b300"},
        "open_string":    {"foreground": "#86b300",  "background": "#f5f2e8"},
        "open_string3":   {"foreground": "#86b300",  "background": "#f5f2e8"},
        "comment":        {"foreground": "#adaeb1",  "font": "ItalicEditorFont"},

        "definition":          {"foreground": "#eba400", "font": "EditorFont"},
        "function_definition": {"foreground": "#eba400"},
        "class_definition":    {"foreground": "#22a4e6"},
        "function_call":       {"foreground": "#eba400"},
        "method_call":         {"foreground": "#eba400"},

        "welcome":   {"foreground": "#adaeb1"},
        "magic":     {"foreground": "#adaeb1"},
        "prompt":    {"foreground": "#f29718"},
        "stdin":     {"foreground": "#4cbf99"},
        "stdout":    {"foreground": "#5c6166"},
        "stderr":    {"foreground": "#e65050"},
        "value":     {"foreground": "#a37acc"},
        "hyperlink": {"foreground": "#55b4d4"},

        "surrounding_parens": {"foreground": "#f29718"},
        # #6b7d8f24 blended to #f8f9fa → #eceef1
        "matched_name":   {"background": "#eceef1"},
        "found":          {"background": "#fff3cc"},
        "current_found":  {"foreground": "#5c6166", "background": "#ffe58a"},
    }),
}

# ───────────────────────────────────────────────────────
#  UI THEMES
# ───────────────────────────────────────────────────────
# Warna alpha dari clean_ui_themes ditangani oleh Thonny sendiri
# (bukan tkinter langsung), sehingga string seperti "#47526640"
# diperbolehkan di sini jika clean() yang memprosesnya.
# Untuk keamanan, semua di-blend juga.

AYU_UI_THEMES = {
    "Ayu Dark": {
        "frame_background":  "#0d1017",
        "text_background":   "#10141c",
        "normal_detail":     "#1b1f29",
        # #47526640 blended to #0d1017 → #1a1e26
        "high_detail":       "#1a1e26",
        "low_detail":        "#090c12",
        "normal_foreground": "#5a6378",
        "high_foreground":   "#bfbdb6",
        "low_foreground":    "#5a6378",
    },
    "Ayu Mirage Dark": {
        "frame_background":  "#1f2430",
        "text_background":   "#242936",
        "normal_detail":     "#171b24",
        # #63759926 blended to #1f2430 → #2a303e
        "high_detail":       "#2a303e",
        "low_detail":        "#1b1f2a",
        "normal_foreground": "#707a8c",
        "high_foreground":   "#cccac2",
        "low_foreground":    "#707a8c",
    },
    "Ayu Light": {
        "frame_background":  "#f8f9fa",
        "text_background":   "#fcfcfc",
        # #6b7d8f1f blended to #f8f9fa → #eff0f2
        "normal_detail":     "#eff0f2",
        # #6b7d8f24 blended to #f8f9fa → #eceef1
        "high_detail":       "#eceef1",
        "low_detail":        "#f1f2f4",
        "normal_foreground": "#828e9f",
        "high_foreground":   "#5c6166",
        "low_foreground":    "#828e9f",
        "custom_menubar":    0,
    },
}

# ───────────────────────────────────────────────────────
#  TITLE BAR (Windows DWM)
# ───────────────────────────────────────────────────────
_DWMWA_USE_IMMERSIVE_DARK_MODE = 20
_DWMWA_BORDER_COLOR = 34
_DWMWA_CAPTION_COLOR = 35
_DWMWA_TEXT_COLOR = 36
_DWMWA_COLOR_DEFAULT = 0xFFFFFFFF
_SWP_FLAGS = 0x0001 | 0x0002 | 0x0004 | 0x0010 | 0x0020  # NOSIZE|NOMOVE|NOZORDER|NOACTIVATE|FRAMECHANGED

# Warna title bar per tema (diturunkan dari palet UI Ayu di file ini)
AYU_TITLEBAR = {
    "Ayu Dark":        {"caption": "#0d1017", "text": "#5a6378", "border": "#1b1f29"},
    "Ayu Mirage Dark": {"caption": "#1f2430", "text": "#707a8c", "border": "#171b24"},
    "Ayu Light":       {"caption": "#f8f9fa", "text": "#828e9f", "border": "#eff0f2"},
}

def _colorref(hex_color: str) -> int:
    """'#RRGGBB' -> COLORREF 0x00BBGGRR."""
    r = int(hex_color[1:3], 16)
    g = int(hex_color[3:5], 16)
    b = int(hex_color[5:7], 16)
    return r | (g << 8) | (b << 16)

def _log(msg: str) -> None:
    import os
    try:
        with open(os.path.join(os.path.expanduser("~"), "ayu_titlebar_log.txt"), "a", encoding="utf-8") as f:
            f.write(msg + "\n")
    except Exception:
        pass


def _apply_titlebar(*_args) -> None:
    _log("_apply_titlebar dipanggil")
    if not sys.platform.startswith("win"):
        return
    try:
        import ctypes
        from ctypes import wintypes

        wb = get_workbench()
        wb.update_idletasks()

        user32 = ctypes.WinDLL("user32", use_last_error=True)
        dwm = ctypes.WinDLL("dwmapi", use_last_error=True)
        user32.GetParent.argtypes = [wintypes.HWND]
        user32.GetParent.restype = wintypes.HWND
        dwm.DwmSetWindowAttribute.argtypes = [
            wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]
        dwm.DwmSetWindowAttribute.restype = ctypes.c_long
        user32.SetWindowPos.argtypes = [
            wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
            ctypes.c_int, ctypes.c_int, wintypes.UINT]

        inner = wb.winfo_id()
        hwnd = user32.GetParent(inner) or inner
        name = wb.get_option("view.ui_theme")
        build = sys.getwindowsversion().build
        _log(f"inner={inner} hwnd={hwnd} theme={name!r} build={build}")

        def set_attr(attr: int, value: int) -> None:
            v = ctypes.c_uint(value)
            hr = dwm.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(v), ctypes.sizeof(v))
            _log(f"  attr={attr} value={value:#x} hresult={hr & 0xFFFFFFFF:#x}")

        colors = AYU_UI_THEMES.get(name)
        if colors is None:
            _log("  tema bukan Ayu, title bar tidak diubah")
        else:
            set_attr(_DWMWA_USE_IMMERSIVE_DARK_MODE, 1 if "dark" in name.lower() else 0)
            if build >= 22000:
                tb = AYU_TITLEBAR[name]
                set_attr(_DWMWA_CAPTION_COLOR, _colorref(tb["caption"]))
                set_attr(_DWMWA_TEXT_COLOR, _colorref(tb["text"]))
                set_attr(_DWMWA_BORDER_COLOR, _colorref(tb["border"]))

        user32.SetWindowPos(hwnd, None, 0, 0, 0, 0, _SWP_FLAGS)
    except Exception as e:
        _log(f"ERROR: {e!r}")
    if not sys.platform.startswith("win"):
        return
    try:
        import ctypes
        from ctypes import wintypes

        wb = get_workbench()
        wb.update_idletasks()

        hwnd = ctypes.windll.user32.GetParent(wb.winfo_id())
        if not hwnd:
            hwnd = wb.winfo_id()

        dwm = ctypes.windll.dwmapi

        def set_attr(attr: int, value: int) -> None:
            v = ctypes.c_uint(value) if value > 0x7FFFFFFF else ctypes.c_int(value)
            dwm.DwmSetWindowAttribute(
                wintypes.HWND(hwnd), wintypes.DWORD(attr),
                ctypes.byref(v), ctypes.sizeof(v),
            )

        name = wb.get_option("view.ui_theme")
        colors = AYU_UI_THEMES.get(name)

        if colors is None:
            # Bukan tema Ayu: kembalikan ke default sistem
            if sys.getwindowsversion().build >= 22000:
                set_attr(_DWMWA_CAPTION_COLOR, _DWMWA_COLOR_DEFAULT)
                set_attr(_DWMWA_TEXT_COLOR, _DWMWA_COLOR_DEFAULT)
                set_attr(_DWMWA_BORDER_COLOR, _DWMWA_COLOR_DEFAULT)
        else:
            is_dark = "dark" in name.lower()
            # Windows 10 20H1+ dan Windows 11: mode gelap/terang
            set_attr(_DWMWA_USE_IMMERSIVE_DARK_MODE, 1 if is_dark else 0)

            # Warna custom: hanya Windows 11
            if sys.getwindowsversion().build >= 22000:
                tb = AYU_TITLEBAR[name]
                set_attr(_DWMWA_CAPTION_COLOR, _colorref(tb["caption"]))
                set_attr(_DWMWA_TEXT_COLOR, _colorref(tb["text"]))
                set_attr(_DWMWA_BORDER_COLOR, _colorref(tb["border"]))

        # Paksa title bar digambar ulang
        ctypes.windll.user32.SetWindowPos(
            wintypes.HWND(hwnd), None, 0, 0, 0, 0, _SWP_FLAGS
        )
    except Exception as e:
        print("Ayu Themes: gagal menerapkan title bar:", e)

DARK_IMAGES = {"tab-close-active": "tab-close-active-clam-dark"}


def load_plugin() -> None:
    wb = get_workbench()

    for name, (parent, settings) in AYU_SYNTAX_THEMES.items():
        wb.add_syntax_theme(name, parent, settings)

    for name, colors in AYU_UI_THEMES.items():
        images = DARK_IMAGES if "dark" in name.lower() else {}
        wb.add_ui_theme(name, "Enhanced Clam", clean(**colors), images)

    # Title bar: terapkan saat startup dan setiap ganti tema
    wb.bind("WorkbenchInitialized", lambda e=None: wb.after(150, _apply_titlebar), True)
    wb.bind("<<ThemeChanged>>", lambda e=None: wb.after(150, _apply_titlebar), True)
    wb = get_workbench()

    for name, (parent, settings) in AYU_SYNTAX_THEMES.items():
        wb.add_syntax_theme(name, parent, settings)

    for name, colors in AYU_UI_THEMES.items():
        images = DARK_IMAGES if "dark" in name.lower() else {}
        wb.add_ui_theme(name, "Enhanced Clam", clean(**colors), images)