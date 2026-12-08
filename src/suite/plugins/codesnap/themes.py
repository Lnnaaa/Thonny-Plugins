"""Color themes, Thonny built-in theme loader, gradients, fonts, and presets for CodeSnap Studio."""

_NAMED_COLORS = {
    "black": "#000000",
    "white": "#ffffff",
    "red": "#ff0000",
    "green": "#008000",
    "blue": "#0000ff",
    "yellow": "#ffff00",
    "cyan": "#00ffff",
    "magenta": "#ff00ff",
    "gray": "#808080",
    "grey": "#808080",
    "darkgray": "#a9a9a9",
    "darkgrey": "#a9a9a9",
    "lightgray": "#d3d3d3",
    "lightgrey": "#d3d3d3",
    "darkgreen": "#006400",
    "darkblue": "#00008b",
    "darkred": "#8b0000",
    "orange": "#ffa500",
    "purple": "#800080",
    "brown": "#a52a2a",
    "navy": "#000080",
    "teal": "#008080",
    "olive": "#808000",
    "maroon": "#800000",
    "silver": "#c0c0c0",
}

THONNY_BUILTIN_THEMES = {
    "Thonny: Default Light": {
        "bg": "#ffffff",
        "header_bg": "#f1f3f5",
        "border": "#d0d7de",
        "fg": "#000000",
        "title": "#4b5563",
        "line_num": "#8c959f",
        "accent": "#7f0055",
        "tokens": {
            "keyword": "#7f0055",
            "builtin": "#7f0055",
            "string": "#2a00ff",
            "number": "#b00040",
            "comment": "#3f7f5f",
            "func": "#000000",
            "class": "#000000",
            "operator": "#000000",
            "decorator": "#7f0055",
        },
    },
    "Thonny: Default Dark": {
        "bg": "#252526",
        "header_bg": "#1e1e1e",
        "border": "#3c3c3c",
        "fg": "#d4d4d4",
        "title": "#9da5b4",
        "line_num": "#858585",
        "accent": "#569cd6",
        "tokens": {
            "keyword": "#569cd6",
            "builtin": "#4ec9b0",
            "string": "#ce9178",
            "number": "#b5cea8",
            "comment": "#6a9955",
            "func": "#dcdcaa",
            "class": "#4ec9b0",
            "operator": "#d4d4d4",
            "decorator": "#c586c0",
        },
    },
    "Thonny: IDLE Classic": {
        "bg": "#ffffff",
        "header_bg": "#efefef",
        "border": "#cccccc",
        "fg": "#000000",
        "title": "#555555",
        "line_num": "#777777",
        "accent": "#0000ff",
        "tokens": {
            "keyword": "#ff7700",
            "builtin": "#900090",
            "string": "#00aa00",
            "number": "#000000",
            "comment": "#dd0000",
            "func": "#0000ff",
            "class": "#0000ff",
            "operator": "#000000",
            "decorator": "#900090",
        },
    },
    "Thonny: IDLE Dark": {
        "bg": "#002240",
        "header_bg": "#001930",
        "border": "#003b6f",
        "fg": "#ffffff",
        "title": "#a8c7fa",
        "line_num": "#7f9db9",
        "accent": "#ff8000",
        "tokens": {
            "keyword": "#ff8000",
            "builtin": "#ff00ff",
            "string": "#02d045",
            "number": "#ffffff",
            "comment": "#dd0000",
            "func": "#5e5eff",
            "class": "#5e5eff",
            "operator": "#ffffff",
            "decorator": "#ff00ff",
        },
    },
    "Thonny: Tomorrow": {
        "bg": "#ffffff",
        "header_bg": "#efefef",
        "border": "#d6d6d6",
        "fg": "#4d4d4c",
        "title": "#666666",
        "line_num": "#8e908c",
        "accent": "#4271ae",
        "tokens": {
            "keyword": "#8959a8",
            "builtin": "#eab700",
            "string": "#718c00",
            "number": "#f5871f",
            "comment": "#8e908c",
            "func": "#4271ae",
            "class": "#eab700",
            "operator": "#3e999f",
            "decorator": "#c82829",
        },
    },
    "Thonny: Tomorrow Night": {
        "bg": "#1d1f21",
        "header_bg": "#16181a",
        "border": "#282a2e",
        "fg": "#c5c8c6",
        "title": "#969896",
        "line_num": "#707880",
        "accent": "#81a2be",
        "tokens": {
            "keyword": "#b294bb",
            "builtin": "#f0c674",
            "string": "#b5bd68",
            "number": "#de935f",
            "comment": "#969896",
            "func": "#81a2be",
            "class": "#f0c674",
            "operator": "#8abeb7",
            "decorator": "#cc6666",
        },
    },
    "Thonny: Tomorrow Night Eighties": {
        "bg": "#2d2d2d",
        "header_bg": "#242424",
        "border": "#393939",
        "fg": "#cccccc",
        "title": "#999999",
        "line_num": "#777777",
        "accent": "#6699cc",
        "tokens": {
            "keyword": "#cc99cc",
            "builtin": "#ffcc66",
            "string": "#99cc99",
            "number": "#f99157",
            "comment": "#999999",
            "func": "#6699cc",
            "class": "#ffcc66",
            "operator": "#66cccc",
            "decorator": "#f2777a",
        },
    },
    "Thonny: Tomorrow Night Blue": {
        "bg": "#002451",
        "header_bg": "#001c40",
        "border": "#00346e",
        "fg": "#ffffff",
        "title": "#bbdaff",
        "line_num": "#7285b7",
        "accent": "#bbdaff",
        "tokens": {
            "keyword": "#ebbbff",
            "builtin": "#ffeead",
            "string": "#d1f1a9",
            "number": "#ffc58f",
            "comment": "#7285b7",
            "func": "#bbdaff",
            "class": "#ffeead",
            "operator": "#99ffff",
            "decorator": "#ff9da4",
        },
    },
    "Thonny: Tomorrow Night Bright": {
        "bg": "#000000",
        "header_bg": "#111111",
        "border": "#2a2a2a",
        "fg": "#eaeaea",
        "title": "#969896",
        "line_num": "#666666",
        "accent": "#7aa6da",
        "tokens": {
            "keyword": "#c397d8",
            "builtin": "#e7c547",
            "string": "#b9ca4a",
            "number": "#e78c45",
            "comment": "#969896",
            "func": "#7aa6da",
            "class": "#e7c547",
            "operator": "#70c0b1",
            "decorator": "#d54e53",
        },
    },
    "Thonny: Zenburn": {
        "bg": "#3f3f3f",
        "header_bg": "#353535",
        "border": "#4f4f4f",
        "fg": "#dcdccc",
        "title": "#9fafaf",
        "line_num": "#7f8f7f",
        "accent": "#93e0e3",
        "tokens": {
            "keyword": "#f0dfaf",
            "builtin": "#efef8f",
            "string": "#cc9393",
            "number": "#8cd0d3",
            "comment": "#7f9f7f",
            "func": "#93e0e3",
            "class": "#efef8f",
            "operator": "#f0efd0",
            "decorator": "#dca3a3",
        },
    },
}

STUDIO_CODE_THEMES = {
    "One Dark Pro": {
        "bg": "#282c34",
        "header_bg": "#21252b",
        "border": "#181a1f",
        "fg": "#abb2bf",
        "title": "#9da5b4",
        "line_num": "#5c6370",
        "accent": "#61afef",
        "tokens": {
            "keyword": "#c678dd",
            "builtin": "#e5c07b",
            "string": "#98c379",
            "number": "#d19a66",
            "comment": "#5c6370",
            "func": "#61afef",
            "class": "#e5c07b",
            "operator": "#56b6c2",
            "decorator": "#e06c75",
        },
    },
    "Dracula": {
        "bg": "#282a36",
        "header_bg": "#21222c",
        "border": "#191a21",
        "fg": "#f8f8f2",
        "title": "#bd93f9",
        "line_num": "#6272a4",
        "accent": "#ff79c6",
        "tokens": {
            "keyword": "#ff79c6",
            "builtin": "#8be9fd",
            "string": "#f1fa8c",
            "number": "#bd93f9",
            "comment": "#6272a4",
            "func": "#50fa7b",
            "class": "#8be9fd",
            "operator": "#ff79c6",
            "decorator": "#ffb86c",
        },
    },
    "Monokai Pro": {
        "bg": "#2d2a2e",
        "header_bg": "#221f22",
        "border": "#19181a",
        "fg": "#fcfcfa",
        "title": "#939293",
        "line_num": "#727072",
        "accent": "#ffd866",
        "tokens": {
            "keyword": "#ff6188",
            "builtin": "#78dce8",
            "string": "#ffd866",
            "number": "#ab9df2",
            "comment": "#727072",
            "func": "#a9dc76",
            "class": "#78dce8",
            "operator": "#ff6188",
            "decorator": "#fc9867",
        },
    },
    "Nord": {
        "bg": "#2e3440",
        "header_bg": "#242933",
        "border": "#1d212a",
        "fg": "#d8dee9",
        "title": "#88c0d0",
        "line_num": "#616e88",
        "accent": "#88c0d0",
        "tokens": {
            "keyword": "#81a1c1",
            "builtin": "#88c0d0",
            "string": "#a3be8c",
            "number": "#b48ead",
            "comment": "#616e88",
            "func": "#88c0d0",
            "class": "#8fbcbb",
            "operator": "#81a1c1",
            "decorator": "#d08770",
        },
    },
    "GitHub Dark": {
        "bg": "#0d1117",
        "header_bg": "#161b22",
        "border": "#30363d",
        "fg": "#c9d1d9",
        "title": "#8b949e",
        "line_num": "#484f58",
        "accent": "#58a6ff",
        "tokens": {
            "keyword": "#ff7b72",
            "builtin": "#79c0ff",
            "string": "#a5d6ff",
            "number": "#79c0ff",
            "comment": "#8b949e",
            "func": "#d2a8ff",
            "class": "#ffa657",
            "operator": "#ff7b72",
            "decorator": "#ffa657",
        },
    },
    "Catppuccin Mocha": {
        "bg": "#1e1e2e",
        "header_bg": "#181825",
        "border": "#11111b",
        "fg": "#cdd6f4",
        "title": "#a6adc8",
        "line_num": "#6c7086",
        "accent": "#cba6f7",
        "tokens": {
            "keyword": "#cba6f7",
            "builtin": "#f9e2af",
            "string": "#a6e3a1",
            "number": "#fab387",
            "comment": "#6c7086",
            "func": "#89b4fa",
            "class": "#f9e2af",
            "operator": "#89dceb",
            "decorator": "#f38ba8",
        },
    },
    "Tokyo Night": {
        "bg": "#1a1b26",
        "header_bg": "#16161e",
        "border": "#101014",
        "fg": "#a9b1d6",
        "title": "#787c99",
        "line_num": "#565f89",
        "accent": "#7aa2f7",
        "tokens": {
            "keyword": "#bb9af7",
            "builtin": "#2ac3de",
            "string": "#9ece6a",
            "number": "#ff9e64",
            "comment": "#565f89",
            "func": "#7aa2f7",
            "class": "#e0af68",
            "operator": "#89ddff",
            "decorator": "#f7768e",
        },
    },
    "Solarized Light": {
        "bg": "#fdf6e3",
        "header_bg": "#eee8d5",
        "border": "#d3cbb8",
        "fg": "#586e75",
        "title": "#657b83",
        "line_num": "#93a1a1",
        "accent": "#268bd2",
        "tokens": {
            "keyword": "#859900",
            "builtin": "#b58900",
            "string": "#2aa198",
            "number": "#d33682",
            "comment": "#93a1a1",
            "func": "#268bd2",
            "class": "#cb4b16",
            "operator": "#859900",
            "decorator": "#dc322f",
        },
    },
}


def _clamp_byte(val):
    return max(0, min(255, int(round(val))))


def _normalize_color(color_val, wb=None, fallback="#abb2bf"):
    if not color_val or not isinstance(color_val, str):
        return fallback
    c = color_val.strip()
    if not c:
        return fallback
    if c.startswith("#"):
        hex_part = c[1:]
        if len(hex_part) == 3:
            return "#" + "".join(ch * 2 for ch in hex_part).lower()
        if len(hex_part) == 6:
            return "#" + hex_part.lower()
        if len(hex_part) == 12:
            r = int(hex_part[0:4], 16) >> 8
            g = int(hex_part[4:8], 16) >> 8
            b = int(hex_part[8:12], 16) >> 8
            return f"#{r:02x}{g:02x}{b:02x}"
    low = c.lower()
    if low in _NAMED_COLORS:
        return _NAMED_COLORS[low]
    if wb is not None:
        try:
            r16, g16, b16 = wb.winfo_rgb(c)
            return f"#{r16 >> 8:02x}{g16 >> 8:02x}{b16 >> 8:02x}"
        except Exception:
            pass
    return fallback


def _hex_to_rgb(hex_col):
    h = hex_col.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _adjust_brightness(hex_col, delta):
    r, g, b = _hex_to_rgb(hex_col)
    return f"#{_clamp_byte(r + delta):02x}{_clamp_byte(g + delta):02x}{_clamp_byte(b + delta):02x}"


def _blend_hex(hex1, hex2, t):
    r1, g1, b1 = _hex_to_rgb(hex1)
    r2, g2, b2 = _hex_to_rgb(hex2)
    r = _clamp_byte(r1 + (r2 - r1) * t)
    g = _clamp_byte(g1 + (g2 - g1) * t)
    b = _clamp_byte(b1 + (b2 - b1) * t)
    return f"#{r:02x}{g:02x}{b:02x}"


def _is_light_bg(hex_col):
    r, g, b = _hex_to_rgb(hex_col)
    return (0.299 * r + 0.587 * g + 0.114 * b) > 140


def _resolve_thonny_theme_settings(theme_name, raw_themes, visited=None):
    """Recursively resolve Thonny syntax theme parent inheritance."""
    if visited is None:
        visited = set()
    if theme_name in visited or theme_name not in raw_themes:
        return {}
    visited.add(theme_name)

    entry = raw_themes[theme_name]
    if isinstance(entry, tuple) and len(entry) == 2:
        parent_name, settings = entry
    elif isinstance(entry, dict):
        parent_name, settings = None, entry
    else:
        return {}

    merged = {}
    if parent_name:
        parent_resolved = _resolve_thonny_theme_settings(parent_name, raw_themes, visited)
        for k, v in parent_resolved.items():
            merged[k] = dict(v) if isinstance(v, dict) else v

    if isinstance(settings, dict):
        for k, v in settings.items():
            if isinstance(v, dict) and isinstance(merged.get(k), dict):
                merged[k].update(v)
            elif isinstance(v, dict):
                merged[k] = dict(v)
            else:
                merged[k] = v

    return merged


def _convert_thonny_settings_to_codesnap(settings, wb=None):
    """Convert resolved Thonny syntax theme dictionary into CodeSnap theme format."""
    def _fg(scope, default):
        entry = settings.get(scope)
        if isinstance(entry, dict) and entry.get("foreground"):
            return _normalize_color(entry["foreground"], wb=wb, fallback=default)
        return default

    def _bg(scope, default):
        entry = settings.get(scope)
        if isinstance(entry, dict) and entry.get("background"):
            return _normalize_color(entry["background"], wb=wb, fallback=default)
        return default

    bg = _bg("TEXT", "#ffffff")
    light = _is_light_bg(bg)
    fg = _fg("TEXT", "#000000" if light else "#d4d4d4")

    header_bg = _adjust_brightness(bg, -14 if light else -10)
    if header_bg == bg:
        header_bg = _adjust_brightness(bg, -18 if light else 14)

    border = _adjust_brightness(bg, -34 if light else -22)
    if border == bg:
        border = _adjust_brightness(bg, 28)

    gutter_fg = _fg("GUTTER", _blend_hex(fg, bg, 0.45))
    title_fg = _blend_hex(fg, bg, 0.25)

    kw_col = _fg("keyword", "#7f0055" if light else "#569cd6")
    builtin_col = _fg("builtin", kw_col)
    def_col = _fg("definition", _fg("function_definition", fg))
    class_col = _fg("class_definition", def_col)
    str_col = _fg("string", "#2a00ff" if light else "#ce9178")
    num_col = _fg("number", fg)
    cmt_col = _fg("comment", "#3f7f5f" if light else "#6a9955")
    op_col = _fg("operator", _fg("surrounding_parens", fg))
    dec_col = _fg("magic", _fg("decorator", kw_col))
    accent_col = def_col if def_col != fg else kw_col

    return {
        "bg": bg,
        "header_bg": header_bg,
        "border": border,
        "fg": fg,
        "title": title_fg,
        "line_num": gutter_fg,
        "accent": accent_col,
        "tokens": {
            "keyword": kw_col,
            "builtin": builtin_col,
            "string": str_col,
            "number": num_col,
            "comment": cmt_col,
            "func": def_col,
            "class": class_col,
            "operator": op_col,
            "decorator": dec_col,
        },
    }


def load_thonny_syntax_themes():
    """Extract all syntax themes registered in the running Thonny workbench."""
    extracted = {}
    active_theme_data = None
    try:
        from thonny import get_workbench

        wb = get_workbench()
        if wb is None:
            return extracted, active_theme_data

        raw_themes = getattr(wb, "_syntax_themes", None)
        if isinstance(raw_themes, dict) and raw_themes:
            for name in raw_themes.keys():
                resolved = _resolve_thonny_theme_settings(name, raw_themes)
                if resolved:
                    extracted[f"Thonny: {name}"] = _convert_thonny_settings_to_codesnap(
                        resolved, wb=wb
                    )
        elif hasattr(wb, "get_syntax_theme_names") and hasattr(wb, "get_syntax_theme"):
            for name in wb.get_syntax_theme_names():
                resolved = wb.get_syntax_theme(name)
                if isinstance(resolved, dict) and resolved:
                    extracted[f"Thonny: {name}"] = _convert_thonny_settings_to_codesnap(
                        resolved, wb=wb
                    )

        active_name = wb.get_option("view.syntax_theme", None)
        if active_name and f"Thonny: {active_name}" in extracted:
            active_theme_data = dict(extracted[f"Thonny: {active_name}"])
    except Exception:
        pass

    return extracted, active_theme_data


CODE_THEMES = {}


def refresh_thonny_themes():
    """Rebuild CODE_THEMES with Thonny's active & built-in themes plus Studio themes."""
    live_thonny, active_data = load_thonny_syntax_themes()

    merged = {}
    if active_data is not None:
        merged["Thonny (Tema Aktif)"] = active_data
    elif "Thonny: Default Light" in THONNY_BUILTIN_THEMES:
        merged["Thonny (Tema Aktif)"] = dict(THONNY_BUILTIN_THEMES["Thonny: Default Light"])

    for k, v in live_thonny.items():
        merged[k] = v
    for k, v in THONNY_BUILTIN_THEMES.items():
        merged.setdefault(k, v)

    for k, v in STUDIO_CODE_THEMES.items():
        merged[k] = v

    CODE_THEMES.clear()
    CODE_THEMES.update(merged)
    return CODE_THEMES


refresh_thonny_themes()

BACKGROUND_PRESETS = {
    "Sunset Coral": ("gradient", "#ff6b6b", "#feca57"),
    "Ocean Blue": ("gradient", "#2193b0", "#6dd5ed"),
    "Purple Haze": ("gradient", "#7f00ff", "#e100ff"),
    "Emerald Mint": ("gradient", "#11998e", "#38ef7d"),
    "Midnight Slate": ("gradient", "#232526", "#414345"),
    "Cyber Neon": ("gradient", "#00f2fe", "#4facfe"),
    "Peach Dusk": ("gradient", "#ee9ca7", "#ffdde1"),
    "Crimson Night": ("gradient", "#2b1055", "#7597de"),
    "Dark Studio": ("solid", "#181a20", None),
    "Light Minimal": ("solid", "#e2e8f0", None),
    "Custom Gradient": ("custom_gradient", "#ff6b6b", "#feca57"),
    "Custom Solid": ("custom_solid", "#2563eb", None),
    "Transparent": ("transparent", None, None),
}

FONT_FAMILIES = {
    "Auto (Best Monospace)": [],
    "Cascadia Code": [
        "C:/Windows/Fonts/CascadiaCode.ttf",
        "C:/Windows/Fonts/CascadiaMono.ttf",
    ],
    "JetBrains Mono": [
        "C:/Windows/Fonts/JetBrainsMono-Regular.ttf",
        "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf",
    ],
    "Fira Code": [
        "C:/Windows/Fonts/FiraCode-Regular.ttf",
        "/usr/share/fonts/truetype/firacode/FiraCode-Regular.ttf",
    ],
    "Consolas": [
        "C:/Windows/Fonts/consola.ttf",
    ],
    "DejaVu Sans Mono": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ],
}

QUICK_PRESETS = {
    "Thonny Active": {
        "theme": "Thonny (Tema Aktif)",
        "bg_preset": "Ocean Blue",
        "win_ctrl": "win11",
        "shadow": True,
        "glass_rim": True,
        "pad_x": 48,
        "pad_y": 48,
        "radius": 12,
    },
    "Thonny Light": {
        "theme": "Thonny: Default Light",
        "bg_preset": "Light Minimal",
        "win_ctrl": "win11",
        "shadow": True,
        "glass_rim": False,
        "pad_x": 48,
        "pad_y": 48,
        "radius": 12,
    },
    "Thonny Dark": {
        "theme": "Thonny: Default Dark",
        "bg_preset": "Midnight Slate",
        "win_ctrl": "win11",
        "shadow": True,
        "glass_rim": True,
        "pad_x": 48,
        "pad_y": 48,
        "radius": 12,
    },
    "Clean Studio": {
        "theme": "One Dark Pro",
        "bg_preset": "Sunset Coral",
        "win_ctrl": "filled",
        "shadow": True,
        "glass_rim": True,
        "pad_x": 48,
        "pad_y": 48,
        "radius": 14,
    },
    "Minimal Dark": {
        "theme": "GitHub Dark",
        "bg_preset": "Midnight Slate",
        "win_ctrl": "gray",
        "shadow": True,
        "glass_rim": True,
        "pad_x": 48,
        "pad_y": 48,
        "radius": 12,
    },
    "Dracula Glow": {
        "theme": "Dracula",
        "bg_preset": "Purple Haze",
        "win_ctrl": "filled",
        "shadow": True,
        "glass_rim": True,
        "pad_x": 56,
        "pad_y": 56,
        "radius": 16,
    },
    "Windows 11": {
        "theme": "Nord",
        "bg_preset": "Ocean Blue",
        "win_ctrl": "win11",
        "shadow": True,
        "glass_rim": True,
        "pad_x": 48,
        "pad_y": 48,
        "radius": 10,
    },
    "Clean Light": {
        "theme": "Solarized Light",
        "bg_preset": "Light Minimal",
        "win_ctrl": "outline",
        "shadow": True,
        "glass_rim": False,
        "pad_x": 48,
        "pad_y": 48,
        "radius": 12,
    },
}