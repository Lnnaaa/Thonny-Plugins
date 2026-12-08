"""Pillow-based high-DPI CodeSnap Studio image renderer."""

import os
import textwrap
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .highlighter import tokenize_code_lines

try:
    from . import themes as _themes_mod
except Exception:
    _themes_mod = None

DEFAULT_FONT_FAMILIES = {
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

FONT_FAMILIES = getattr(_themes_mod, "FONT_FAMILIES", DEFAULT_FONT_FAMILIES)


def _hex_to_rgba(hex_color, alpha=255):
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 3:
        hex_color = "".join(c * 2 for c in hex_color)
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return (r, g, b, alpha)


def load_monospace_font(size_px, font_family="Auto (Best Monospace)"):
    """Locate requested monospace TrueType font with cross-platform fallback."""
    preferred = list(FONT_FAMILIES.get(font_family, []))
    default_candidates = [
        # Windows
        "C:/Windows/Fonts/CascadiaCode.ttf",
        "C:/Windows/Fonts/CascadiaMono.ttf",
        "C:/Windows/Fonts/JetBrainsMono-Regular.ttf",
        "C:/Windows/Fonts/FiraCode-Regular.ttf",
        "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/lucon.ttf",
        # Linux
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
        "/usr/share/fonts/truetype/ubuntu/UbuntuMono-R.ttf",
        # macOS
        "/System/Library/Fonts/Menlo.ttc",
        "/System/Library/Fonts/Monaco.ttf",
        "/Library/Fonts/SF-Mono-Regular.otf",
    ]

    for path in preferred + default_candidates:
        if os.path.exists(path) or not os.path.dirname(path):
            try:
                return ImageFont.truetype(path, size=size_px)
            except Exception:
                continue

    try:
        return ImageFont.load_default(size=size_px)
    except TypeError:
        return ImageFont.load_default()


def load_ui_font(size_px):
    """Locate a clean sans-serif font for window titles and watermarks."""
    candidates = [
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size_px)
            except Exception:
                continue
    return load_monospace_font(size_px)


def load_caption_font(size_px):
    """Serif italic font (Times New Roman Italic style) for the watermark caption."""
    candidates = [
        "C:/Windows/Fonts/timesi.ttf",
        "/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf",
        "/Library/Fonts/Times New Roman Italic.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size_px)
            except Exception:
                continue
    return load_ui_font(size_px)


def create_gradient_image(width, height, color1_hex, color2_hex, angle="diagonal"):
    """Generate a smooth, band-free gradient RGBA image."""
    c1 = _hex_to_rgba(color1_hex)
    c2 = _hex_to_rgba(color2_hex)

    grad_w = max(2, min(256, width))
    grad_h = max(2, min(256, height))
    small = Image.new("RGBA", (grad_w, grad_h))
    px = small.load()

    for y in range(grad_h):
        ny = y / float(grad_h - 1 or 1)
        for x in range(grad_w):
            nx = x / float(grad_w - 1 or 1)
            if angle == "horizontal":
                t = nx
            elif angle == "vertical":
                t = ny
            else:
                t = (nx + ny) * 0.5
            r = int(c1[0] + (c2[0] - c1[0]) * t)
            g = int(c1[1] + (c2[1] - c1[1]) * t)
            b = int(c1[2] + (c2[2] - c1[2]) * t)
            px[x, y] = (r, g, b, 255)

    return small.resize((width, height), Image.Resampling.BICUBIC)


def parse_highlight_lines(spec_str):
    """Parse strings like '2, 5-8, 12' into a set of integer line numbers."""
    highlighted = set()
    if not spec_str or not spec_str.strip():
        return highlighted
    for part in spec_str.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            bounds = part.split("-", 1)
            try:
                a = int(bounds[0].strip())
                b = int(bounds[1].strip())
                if a <= b:
                    highlighted.update(range(a, b + 1))
            except ValueError:
                continue
        else:
            try:
                highlighted.add(int(part))
            except ValueError:
                continue
    return highlighted


def prepare_code_text(code_text, auto_dedent=True, tab_width=4):
    """Normalize newlines, tabs, trailing whitespace, and optional common indentation."""
    normalized = code_text.replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized.split("\n")
    leading_trimmed = 0
    while lines and not lines[0].strip():
        lines.pop(0)
        leading_trimmed += 1
    while lines and not lines[-1].strip():
        lines.pop()

    if not lines:
        return "", leading_trimmed

    cleaned = "\n".join(line.rstrip() for line in lines)
    cleaned = cleaned.replace("\t", " " * tab_width)
    if auto_dedent:
        cleaned = textwrap.dedent(cleaned)
    return cleaned, leading_trimmed


def get_shadow_min_padding(scale=1):
    """Return (min_x, min_top, min_bottom) in pixels needed so drop shadow never clips."""
    scale = max(1, int(scale))
    shadow_offset_y = int(14 * scale)
    blur_radius = max(4, int(22 * scale))
    spread = int(round(2.2 * blur_radius))
    min_x = spread
    min_top = max(0, spread - shadow_offset_y)
    min_bottom = spread + shadow_offset_y
    return min_x, min_top, min_bottom


def _draw_watermark_footer(
    canvas,
    card_x,
    card_y,
    card_w,
    card_h,
    watermark_text,
    bg_mode,
    scale,
):
    """Render 'Capture by Thonny CodeSnap' cleanly below the code card."""
    wm_text = watermark_text.strip()
    if not wm_text:
        return

    wm_font = load_caption_font(int(26 * scale))
    wm_bbox = wm_font.getbbox(wm_text)
    wm_w = wm_bbox[2] - wm_bbox[0]
    wm_h = wm_bbox[3] - wm_bbox[1]

    canvas_w, canvas_h = canvas.size
    card_bottom = card_y + card_h
    footer_space = max(wm_h + int(12 * scale), canvas_h - card_bottom)

    wm_x = (canvas_w - wm_w) // 2 - wm_bbox[0]
    wm_y = card_bottom + (footer_space - wm_h) // 2 - wm_bbox[1]

    overlay = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    draw.text(
        (wm_x, wm_y + max(1, scale)),
        wm_text,
        font=wm_font,
        fill=(0, 0, 0, 95),
    )
    wm_color = (222, 222, 222, 245)

    draw.text((wm_x, wm_y), wm_text, font=wm_font, fill=wm_color)
    canvas.alpha_composite(overlay)


def render_codesnap(
    code_text,
    theme,
    bg_mode="gradient",
    bg_color1="#ff6b6b",
    bg_color2="#feca57",
    gradient_angle="diagonal",
    window_title="snippet.py",
    show_title=True,
    window_controls="filled",
    show_line_numbers=True,
    start_line_number=1,
    auto_dedent=True,
    tab_width=4,
    font_family="Auto (Best Monospace)",
    font_size=16,
    line_spacing=1.48,
    padding_x=48,
    padding_y=48,
    corner_radius=14,
    show_shadow=True,
    glass_rim=True,
    highlight_lines_spec="",
    scale=2,
    watermark="Capture by Thonny CodeSnap",
):
    """Render a complete studio-grade CodeSnap RGBA Pillow Image."""
    scale = max(1, int(scale))
    tab_width = max(1, int(tab_width))
    processed_code, trimmed_top = prepare_code_text(
        code_text, auto_dedent=auto_dedent, tab_width=tab_width
    )
    effective_start_line = max(1, int(start_line_number) + trimmed_top)

    try:
        tokenized_lines = tokenize_code_lines(processed_code, tab_width=tab_width)
    except TypeError:
        tokenized_lines = tokenize_code_lines(processed_code)

    total_lines = len(tokenized_lines)
    highlighted_set = parse_highlight_lines(highlight_lines_spec)

    scaled_font_size = int(font_size * scale)
    code_font = load_monospace_font(scaled_font_size, font_family=font_family)
    title_font = load_ui_font(max(10 * scale, int(font_size * 0.82 * scale)))

    bbox = code_font.getbbox("Mg")
    char_h = max(scaled_font_size, bbox[3] - bbox[1])
    line_height = int(char_h * float(line_spacing))
    char_w = code_font.getlength("M")

    max_line_no = effective_start_line + total_lines - 1
    digits = max(2, len(str(max_line_no)))
    gutter_w = int((digits + 2.2) * char_w) if show_line_numbers else 0

    inner_pad_x = int(max(22, font_size * 1.35) * scale)
    inner_pad_top = int(max(16, font_size * 1.0) * scale)
    inner_pad_bottom = int(max(20, font_size * 1.2) * scale)

    has_header = (window_controls != "none") or (show_title and bool(window_title.strip()))
    header_h = int(max(36, font_size * 2.1) * scale) if has_header else 0

    max_code_px = 0
    for segments in tokenized_lines:
        line_str = "".join(seg[0] for seg in segments)
        w = code_font.getlength(line_str)
        if w > max_code_px:
            max_code_px = w

    min_card_w = int(320 * scale)
    card_w = max(min_card_w, int(inner_pad_x * 2 + gutter_w + max_code_px + 12 * scale))
    code_area_h = max(line_height, total_lines * line_height)
    card_h = header_h + inner_pad_top + code_area_h + inner_pad_bottom

    pad_x_px = int(padding_x * scale)
    pad_y_px = int(padding_y * scale)

    has_watermark = bool(watermark and watermark.strip())
    min_footer_px = int(46 * scale) if has_watermark else 0

    if show_shadow:
        shadow_min_x, shadow_min_top, shadow_min_bottom = get_shadow_min_padding(scale)
        pad_x_px = max(pad_x_px, shadow_min_x)
        top_pad_px = max(pad_y_px, shadow_min_top)
        bottom_pad_px = max(pad_y_px, shadow_min_bottom, min_footer_px)
    else:
        top_pad_px = pad_y_px
        bottom_pad_px = max(pad_y_px, min_footer_px)

    canvas_w = card_w + pad_x_px * 2
    canvas_h = card_h + top_pad_px + bottom_pad_px

    if bg_mode == "transparent":
        canvas = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    elif bg_mode in ("gradient", "custom_gradient") and bg_color1 and bg_color2:
        canvas = create_gradient_image(canvas_w, canvas_h, bg_color1, bg_color2, angle=gradient_angle)
    else:
        solid = _hex_to_rgba(bg_color1 or "#1e222a", 255)
        canvas = Image.new("RGBA", (canvas_w, canvas_h), solid)

    card_x = pad_x_px
    card_y = top_pad_px
    radius_px = int(corner_radius * scale)

    if show_shadow:
        shadow_layer = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
        shadow_draw = ImageDraw.Draw(shadow_layer)
        shadow_offset_y = int(14 * scale)
        blur_radius = max(4, int(22 * scale))
        shadow_draw.rounded_rectangle(
            [
                card_x,
                card_y + shadow_offset_y,
                card_x + card_w,
                card_y + card_h + shadow_offset_y,
            ],
            radius=radius_px,
            fill=(0, 0, 0, 150),
        )
        shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=blur_radius))
        canvas = Image.alpha_composite(canvas, shadow_layer)

    card_img = Image.new("RGBA", (card_w, card_h), _hex_to_rgba(theme["bg"]))
    card_draw = ImageDraw.Draw(card_img)

    if has_header:
        card_draw.rectangle([0, 0, card_w, header_h], fill=_hex_to_rgba(theme["header_bg"]))
        card_draw.line(
            [(0, header_h), (card_w, header_h)],
            fill=_hex_to_rgba(theme.get("border", "#181a1f"), 180),
            width=max(1, scale),
        )

        if window_controls == "win11":
            icon_w = int(28 * scale)
            icon_sz = max(5, int(5 * scale))
            cy = header_h // 2
            ctrl_col = _hex_to_rgba(theme.get("title", theme["line_num"]))
            stroke_w = max(1, int(1.3 * scale))

            cx_close = card_w - int(22 * scale)
            card_draw.line(
                [(cx_close - icon_sz, cy - icon_sz), (cx_close + icon_sz, cy + icon_sz)],
                fill=ctrl_col,
                width=stroke_w,
            )
            card_draw.line(
                [(cx_close - icon_sz, cy + icon_sz), (cx_close + icon_sz, cy - icon_sz)],
                fill=ctrl_col,
                width=stroke_w,
            )
            cx_max = cx_close - icon_w
            card_draw.rectangle(
                [cx_max - icon_sz, cy - icon_sz, cx_max + icon_sz, cy + icon_sz],
                outline=ctrl_col,
                width=stroke_w,
            )
            cx_min = cx_max - icon_w
            card_draw.line(
                [(cx_min - icon_sz, cy), (cx_min + icon_sz, cy)],
                fill=ctrl_col,
                width=stroke_w,
            )
        elif window_controls != "none":
            dot_r = max(4, int(min(8, font_size * 0.36) * scale))
            dot_gap = int(dot_r * 3.3)
            start_dot_x = int(18 * scale) + dot_r
            center_dot_y = header_h // 2

            if window_controls == "gray":
                dot_colors = ["#5c6370", "#5c6370", "#5c6370"]
            else:
                dot_colors = ["#ff5f56", "#ffbd2e", "#27c93f"]

            for idx, col_hex in enumerate(dot_colors):
                cx = start_dot_x + idx * dot_gap
                bbox_dot = [cx - dot_r, center_dot_y - dot_r, cx + dot_r, center_dot_y + dot_r]
                if window_controls == "outline":
                    card_draw.ellipse(
                        bbox_dot,
                        outline=_hex_to_rgba(col_hex),
                        width=max(1, int(1.6 * scale)),
                    )
                else:
                    card_draw.ellipse(bbox_dot, fill=_hex_to_rgba(col_hex))

        if show_title and window_title.strip():
            title_str = window_title.strip()
            t_bbox = title_font.getbbox(title_str)
            tw = t_bbox[2] - t_bbox[0]
            th = t_bbox[3] - t_bbox[1]
            tx = max(int(85 * scale), (card_w - tw) // 2)
            ty = (header_h - th) // 2 - t_bbox[1]
            card_draw.text(
                (tx, ty),
                title_str,
                font=title_font,
                fill=_hex_to_rgba(theme.get("title", theme["line_num"])),
            )

    token_palette = theme["tokens"]
    default_fg = _hex_to_rgba(theme["fg"])
    line_num_fg = _hex_to_rgba(theme["line_num"])
    accent_rgba = _hex_to_rgba(theme.get("accent", "#61afef"), 38)
    accent_bar_rgba = _hex_to_rgba(theme.get("accent", "#61afef"), 230)

    y_cursor = header_h + inner_pad_top
    for line_idx, segments in enumerate(tokenized_lines):
        current_line_no = effective_start_line + line_idx
        is_highlighted = current_line_no in highlighted_set
        dim_alpha = 115 if (highlighted_set and not is_highlighted) else 255

        if is_highlighted:
            hl_top = y_cursor - int(line_height * 0.12)
            hl_bottom = hl_top + line_height
            hl_overlay = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
            hl_draw = ImageDraw.Draw(hl_overlay)
            hl_draw.rectangle([0, hl_top, card_w, hl_bottom], fill=accent_rgba)
            hl_draw.rectangle([0, hl_top, max(3, int(4 * scale)), hl_bottom], fill=accent_bar_rgba)
            card_img = Image.alpha_composite(card_img, hl_overlay)
            card_draw = ImageDraw.Draw(card_img)

        if show_line_numbers:
            ln_str = str(current_line_no).rjust(digits)
            ln_col = (
                _hex_to_rgba(theme.get("accent", theme["fg"]), 255)
                if is_highlighted
                else (line_num_fg[0], line_num_fg[1], line_num_fg[2], dim_alpha)
            )
            card_draw.text(
                (inner_pad_x, y_cursor),
                ln_str,
                font=code_font,
                fill=ln_col,
            )

        x_cursor = float(inner_pad_x + gutter_w)
        for text_seg, tok_cat in segments:
            if not text_seg:
                continue
            color_hex = token_palette.get(tok_cat, theme["fg"])
            base_rgba = _hex_to_rgba(color_hex) if color_hex else default_fg
            rgba = (base_rgba[0], base_rgba[1], base_rgba[2], dim_alpha)
            card_draw.text((x_cursor, y_cursor), text_seg, font=code_font, fill=rgba)
            x_cursor += code_font.getlength(text_seg)

        y_cursor += line_height

    if radius_px > 0:
        ss = 2
        mask_big = Image.new("L", (card_w * ss, card_h * ss), 0)
        mask_draw = ImageDraw.Draw(mask_big)
        mask_draw.rounded_rectangle(
            [0, 0, card_w * ss - 1, card_h * ss - 1],
            radius=radius_px * ss,
            fill=255,
        )
        mask = mask_big.resize((card_w, card_h), Image.Resampling.LANCZOS)
        card_img.putalpha(mask)

    border_layer = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    border_draw = ImageDraw.Draw(border_layer)
    border_draw.rounded_rectangle(
        [0, 0, card_w - 1, card_h - 1],
        radius=radius_px,
        outline=_hex_to_rgba(theme.get("border", "#000000"), 140),
        width=max(1, scale),
    )
    if glass_rim and card_w > 10 and card_h > 10:
        inset = max(1, scale)
        border_draw.rounded_rectangle(
            [inset, inset, card_w - 1 - inset, card_h - 1 - inset],
            radius=max(0, radius_px - inset),
            outline=(255, 255, 255, 42),
            width=max(1, scale),
        )
    card_img = Image.alpha_composite(card_img, border_layer)

    canvas.alpha_composite(card_img, (card_x, card_y))

    if has_watermark:
        _draw_watermark_footer(
            canvas=canvas,
            card_x=card_x,
            card_y=card_y,
            card_w=card_w,
            card_h=card_h,
            watermark_text=watermark,
            bg_mode=bg_mode,
            scale=scale,
        )

    return canvas