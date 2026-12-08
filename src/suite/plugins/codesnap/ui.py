"""Tkinter UI dialog for Thonny CodeSnap Studio."""

import json
import os
import threading
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox, ttk
from PIL import Image, ImageDraw, ImageTk

from thonny import get_workbench

from .clipboard import copy_image_to_clipboard
from .renderer import FONT_FAMILIES, get_shadow_min_padding, render_codesnap
from . import themes as _themes_mod

CODE_THEMES = _themes_mod.CODE_THEMES
BACKGROUND_PRESETS = _themes_mod.BACKGROUND_PRESETS
QUICK_PRESETS = _themes_mod.QUICK_PRESETS

# Studio dark UI palette
BG_ROOT = "#111318"
BG_SIDEBAR = "#161920"
BG_CARD = "#1e222b"
BG_INPUT = "#252a36"
BG_HOVER = "#2f3646"
BORDER_CARD = "#2d3342"
FG_PRIMARY = "#f1f5f9"
FG_SECONDARY = "#94a3b8"
ACCENT_BLUE = "#3b82f6"
ACCENT_BLUE_HOVER = "#2563eb"
ACCENT_GREEN = "#10b981"
ACCENT_GREEN_HOVER = "#059669"

DEFAULT_WATERMARK_TEXT = "Capture by Thonny CodeSnap"

_RAW_SHADOW_X, _RAW_SHADOW_TOP, _ = get_shadow_min_padding(scale=1)
SHADOW_MIN_PAD_X = ((_RAW_SHADOW_X + 3) // 4) * 4
SHADOW_MIN_PAD_Y = ((_RAW_SHADOW_TOP + 3) // 4) * 4


def _create_checkerboard(width, height, cell=12):
    """Generate a subtle dark checkerboard image to preview transparent backgrounds."""
    w = max(1, int(width))
    h = max(1, int(height))
    c1 = (30, 34, 43, 255)
    c2 = (40, 45, 56, 255)
    img = Image.new("RGBA", (w, h), c1)
    draw = ImageDraw.Draw(img)
    for y in range(0, h, cell):
        row = y // cell
        for x in range(0, w, cell):
            col = x // cell
            if (row + col) % 2 == 1:
                draw.rectangle([x, y, x + cell - 1, y + cell - 1], fill=c2)
    return img


class CodeSnapDialog(tk.Toplevel):
    """Studio modal dialog for customizing and exporting code snapshots."""

    def __init__(
        self,
        master=None,
        code_text="",
        initial_title=None,
        start_line=1,
        *,
        parent=None,
        filename=None,
        title=None,
        editor_text_widget=None,
        **kwargs,
    ):
        resolved_master = master if master is not None else parent
        if resolved_master is None:
            resolved_master = get_workbench()

        super().__init__(resolved_master)
        self.title("CodeSnap Studio")
        self.configure(bg=BG_ROOT)
        self.transient(resolved_master)

        if not code_text and "code" in kwargs:
            code_text = kwargs.pop("code")

        resolved_title = (
            initial_title
            or filename
            or title
            or kwargs.get("file_name")
            or "snippet.py"
        )

        self.code_text = code_text or ""
        self.initial_title = os.path.basename(str(resolved_title)) or "snippet.py"
        self.initial_start_line = max(1, int(start_line or 1))
        self.editor_text_widget = editor_text_widget

        if hasattr(_themes_mod, "refresh_thonny_themes"):
            _themes_mod.refresh_thonny_themes()

        self.rendered_image = None
        self.preview_tk_image = None
        self._render_after_id = None
        self._render_generation = 0
        self._zoom_mode = "fit"
        self._slider_registry = []
        self._suspend_custom_tracking = True

        self._load_saved_options()
        self._configure_ttk_style()
        self._build_layout()
        self._sync_shadow_padding_constraints()
        self._install_custom_tracking()

        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        win_w = min(1240, max(920, int(sw * 0.80)))
        win_h = min(840, max(620, int(sh * 0.82)))
        pos_x = max(0, (sw - win_w) // 2)
        pos_y = max(0, (sh - win_h) // 2)
        self.geometry(f"{win_w}x{win_h}+{pos_x}+{pos_y}")
        self.minsize(860, 560)

        self.bind("<Control-c>", lambda e: self._on_copy())
        self.bind("<Control-s>", lambda e: self._on_save())
        self.bind("<Escape>", lambda e: self._on_close())
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self.after(40, self._render_now)
        self.grab_set()
        self.focus_set()

    def _default_theme_name(self):
        if "One Dark Pro" in CODE_THEMES:
            return "One Dark Pro"
        return next(iter(CODE_THEMES))

    def _default_bg_name(self):
        if "Sunset Coral" in BACKGROUND_PRESETS:
            return "Sunset Coral"
        return next(iter(BACKGROUND_PRESETS))

    def _load_saved_options(self):
        wb = get_workbench()
        saved_theme = wb.get_option("codesnap.theme", self._default_theme_name())
        if saved_theme not in CODE_THEMES:
            saved_theme = self._default_theme_name()

        saved_bg = wb.get_option("codesnap.bg_preset", self._default_bg_name())
        if saved_bg not in BACKGROUND_PRESETS:
            saved_bg = self._default_bg_name()

        saved_font = wb.get_option("codesnap.font_family", "Auto (Best Monospace)")
        if saved_font not in FONT_FAMILIES:
            saved_font = next(iter(FONT_FAMILIES))

        self.var_preset = tk.StringVar(value=wb.get_option("codesnap.preset", "Custom"))
        self.var_theme = tk.StringVar(value=saved_theme)
        self.var_bg_preset = tk.StringVar(value=saved_bg)
        self.var_custom_c1 = tk.StringVar(value=wb.get_option("codesnap.custom_c1", "#ff6b6b"))
        self.var_custom_c2 = tk.StringVar(value=wb.get_option("codesnap.custom_c2", "#feca57"))
        self.var_grad_angle = tk.StringVar(value=wb.get_option("codesnap.grad_angle", "diagonal"))

        self.var_title = tk.StringVar(value=self.initial_title)
        self.var_show_title = tk.BooleanVar(value=wb.get_option("codesnap.show_title", True))
        self.var_win_ctrl = tk.StringVar(value=wb.get_option("codesnap.win_ctrl", "filled"))

        self.var_font_family = tk.StringVar(value=saved_font)
        self.var_font_size = tk.IntVar(value=wb.get_option("codesnap.font_size", 16))
        self.var_line_spacing = tk.DoubleVar(value=wb.get_option("codesnap.line_spacing", 1.48))
        self.var_pad_x = tk.IntVar(value=wb.get_option("codesnap.pad_x", 48))
        self.var_pad_y = tk.IntVar(value=wb.get_option("codesnap.pad_y", 48))
        self.var_radius = tk.IntVar(value=wb.get_option("codesnap.radius", 14))
        self.var_tab_width = tk.IntVar(value=wb.get_option("codesnap.tab_width", 4))

        self.var_line_nums = tk.BooleanVar(value=wb.get_option("codesnap.line_nums", True))
        self.var_start_line = tk.IntVar(value=self.initial_start_line)
        self.var_dedent = tk.BooleanVar(value=wb.get_option("codesnap.dedent", True))
        self.var_shadow = tk.BooleanVar(value=wb.get_option("codesnap.shadow", True))
        self.var_glass_rim = tk.BooleanVar(value=wb.get_option("codesnap.glass_rim", True))

        self.var_highlight_lines = tk.StringVar(value="")
        self.var_show_watermark = tk.BooleanVar(
            value=wb.get_option("codesnap.show_watermark", True)
        )
        self.var_watermark = tk.StringVar(
            value=wb.get_option("codesnap.watermark", DEFAULT_WATERMARK_TEXT)
        )
        self.var_scale = tk.IntVar(value=wb.get_option("codesnap.scale", 2))

    def _save_options(self):
        wb = get_workbench()
        wb.set_option("codesnap.preset", self.var_preset.get())
        wb.set_option("codesnap.theme", self.var_theme.get())
        wb.set_option("codesnap.bg_preset", self.var_bg_preset.get())
        wb.set_option("codesnap.custom_c1", self.var_custom_c1.get())
        wb.set_option("codesnap.custom_c2", self.var_custom_c2.get())
        wb.set_option("codesnap.grad_angle", self.var_grad_angle.get())
        wb.set_option("codesnap.show_title", self.var_show_title.get())
        wb.set_option("codesnap.win_ctrl", self.var_win_ctrl.get())
        wb.set_option("codesnap.font_family", self.var_font_family.get())
        wb.set_option("codesnap.font_size", int(self.var_font_size.get()))
        wb.set_option("codesnap.line_spacing", float(self.var_line_spacing.get()))
        wb.set_option("codesnap.pad_x", int(self.var_pad_x.get()))
        wb.set_option("codesnap.pad_y", int(self.var_pad_y.get()))
        wb.set_option("codesnap.radius", int(self.var_radius.get()))
        wb.set_option("codesnap.tab_width", int(self.var_tab_width.get()))
        wb.set_option("codesnap.line_nums", self.var_line_nums.get())
        wb.set_option("codesnap.dedent", self.var_dedent.get())
        wb.set_option("codesnap.shadow", self.var_shadow.get())
        wb.set_option("codesnap.glass_rim", self.var_glass_rim.get())
        wb.set_option("codesnap.show_watermark", self.var_show_watermark.get())
        wb.set_option("codesnap.watermark", self.var_watermark.get())
        wb.set_option("codesnap.scale", int(self.var_scale.get()))
        if self.var_preset.get() == "Custom":
            self._store_custom_profile()

    # --- Custom profile (pengaturan pengguna) ---
    _CUSTOM_PROFILE_VARS = (
        "theme", "bg_preset", "custom_c1", "custom_c2", "grad_angle",
        "show_title", "win_ctrl", "font_family", "font_size", "line_spacing",
        "pad_x", "pad_y", "radius", "tab_width", "line_nums", "dedent",
        "shadow", "glass_rim", "show_watermark", "watermark", "scale",
    )

    def _snapshot_custom_profile(self):
        data = {}
        for key in self._CUSTOM_PROFILE_VARS:
            try:
                data[key] = getattr(self, "var_" + key).get()
            except (tk.TclError, ValueError):
                continue
        return data

    def _store_custom_profile(self):
        try:
            get_workbench().set_option(
                "codesnap.custom_profile", json.dumps(self._snapshot_custom_profile())
            )
        except (TypeError, ValueError):
            pass

    def _restore_custom_profile(self):
        raw = get_workbench().get_option("codesnap.custom_profile", "")
        try:
            data = json.loads(raw) if raw else None
        except (TypeError, ValueError):
            data = None
        if not isinstance(data, dict):
            return False

        valid = {
            "theme": CODE_THEMES,
            "bg_preset": BACKGROUND_PRESETS,
            "font_family": FONT_FAMILIES,
        }
        for key in self._CUSTOM_PROFILE_VARS:
            if key not in data:
                continue
            if key in valid and data[key] not in valid[key]:
                continue
            try:
                getattr(self, "var_" + key).set(data[key])
            except (tk.TclError, ValueError):
                continue
        return True

    def _install_custom_tracking(self):
        """Any manual edit switches the preset label to 'Custom' and stores the profile."""
        for key in self._CUSTOM_PROFILE_VARS:
            getattr(self, "var_" + key).trace_add("write", self._on_setting_edited)
        self._suspend_custom_tracking = False

    def _on_setting_edited(self, *_args):
        if self._suspend_custom_tracking:
            return
        if self.var_preset.get() != "Custom":
            self.var_preset.set("Custom")
        self._store_custom_profile()

    def _refresh_slider_widgets(self):
        for variable, scale, label, fmt in self._slider_registry:
            try:
                value = variable.get()
                scale.set(value)
                label.config(text=fmt.format(value))
            except (tk.TclError, ValueError):
                continue

    def _on_close(self):
        self._save_options()
        self.destroy()

    def _configure_ttk_style(self):
        style = ttk.Style(self)
        style.configure(
            "Studio.TCombobox",
            fieldbackground=BG_INPUT,
            background=BG_HOVER,
            foreground=FG_PRIMARY,
            arrowcolor=FG_PRIMARY,
            bordercolor=BORDER_CARD,
            lightcolor=BG_INPUT,
            darkcolor=BG_INPUT,
            padding=4,
        )
        style.map(
            "Studio.TCombobox",
            fieldbackground=[("readonly", BG_INPUT), ("disabled", "#181b22")],
            foreground=[("readonly", FG_PRIMARY), ("disabled", "#64748b")],
        )
        style.configure(
            "Studio.Vertical.TScrollbar",
            gripcount=0,
            background="#334155",
            darkcolor=BG_SIDEBAR,
            lightcolor=BG_SIDEBAR,
            troughcolor=BG_SIDEBAR,
            bordercolor=BG_SIDEBAR,
            arrowcolor=FG_SECONDARY,
            width=8,
        )

    def _build_layout(self):
        container = tk.Frame(self, bg=BG_ROOT)
        container.pack(fill="both", expand=True)

        # --- LEFT SIDEBAR ---
        sidebar_outer = tk.Frame(container, bg=BG_SIDEBAR, width=326)
        sidebar_outer.pack(side="left", fill="y")
        sidebar_outer.pack_propagate(False)

        sb_header = tk.Frame(sidebar_outer, bg=BG_SIDEBAR, pady=12, padx=16)
        sb_header.pack(fill="x")
        tk.Label(
            sb_header,
            text="CodeSnap Studio",
            font=("Segoe UI", 12, "bold"),
            bg=BG_SIDEBAR,
            fg=FG_PRIMARY,
        ).pack(side="left")

        reset_btn = tk.Label(
            sb_header,
            text="Reset",
            font=("Segoe UI", 9),
            bg=BG_INPUT,
            fg=FG_SECONDARY,
            padx=8,
            pady=2,
            cursor="hand2",
        )
        reset_btn.pack(side="right")
        reset_btn.bind("<Button-1>", lambda e: self._reset_defaults())

        tk.Frame(sidebar_outer, bg=BORDER_CARD, height=1).pack(fill="x")

        scroll_wrap = tk.Frame(sidebar_outer, bg=BG_SIDEBAR)
        scroll_wrap.pack(fill="both", expand=True)

        self.sb_canvas = tk.Canvas(
            scroll_wrap, bg=BG_SIDEBAR, highlightthickness=0, bd=0, width=310
        )
        sb_scrollbar = ttk.Scrollbar(
            scroll_wrap,
            orient="vertical",
            command=self.sb_canvas.yview,
            style="Studio.Vertical.TScrollbar",
        )
        self.sb_inner = tk.Frame(self.sb_canvas, bg=BG_SIDEBAR, padx=14, pady=10)

        self.sb_inner.bind(
            "<Configure>",
            lambda e: self.sb_canvas.configure(scrollregion=self.sb_canvas.bbox("all")),
        )
        self.sb_canvas.create_window((0, 0), window=self.sb_inner, anchor="nw", width=310)
        self.sb_canvas.configure(yscrollcommand=sb_scrollbar.set)

        self.sb_canvas.pack(side="left", fill="both", expand=True)
        sb_scrollbar.pack(side="right", fill="y")

        self.sb_canvas.bind(
            "<Enter>",
            lambda e: self.sb_canvas.bind_all(
                "<MouseWheel>",
                lambda ev: self.sb_canvas.yview_scroll(int(-1 * (ev.delta / 120)), "units"),
            ),
        )
        self.sb_canvas.bind("<Leave>", lambda e: self.sb_canvas.unbind_all("<MouseWheel>"))

        self._build_sidebar_sections(self.sb_inner)

        # --- RIGHT PREVIEW STAGE ---
        right_panel = tk.Frame(container, bg=BG_ROOT)
        right_panel.pack(side="right", fill="both", expand=True)

        toolbar = tk.Frame(right_panel, bg=BG_SIDEBAR, height=48, padx=16)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)

        self.info_label = tk.Label(
            toolbar,
            text="Rendering...",
            font=("Segoe UI", 9),
            bg=BG_SIDEBAR,
            fg=FG_SECONDARY,
        )
        self.info_label.pack(side="left", pady=12)

        zoom_box = tk.Frame(toolbar, bg=BG_SIDEBAR)
        zoom_box.pack(side="right", pady=10)

        for label, cmd in [
            ("Fit", lambda: self._set_zoom("fit")),
            ("100%", lambda: self._set_zoom(1.0)),
            ("-", lambda: self._step_zoom(-0.15)),
            ("+", lambda: self._step_zoom(0.15)),
        ]:
            b = tk.Label(
                zoom_box,
                text=label,
                font=("Segoe UI", 9, "bold"),
                bg=BG_INPUT,
                fg=FG_PRIMARY,
                padx=8,
                pady=3,
                cursor="hand2",
            )
            b.pack(side="left", padx=2)
            b.bind("<Button-1>", lambda e, c=cmd: c())

        tk.Frame(right_panel, bg=BORDER_CARD, height=1).pack(fill="x")

        self.preview_canvas = tk.Canvas(
            right_panel, bg=BG_ROOT, highlightthickness=0, bd=0
        )
        self.preview_canvas.pack(fill="both", expand=True, padx=16, pady=16)
        self.preview_canvas.bind("<Configure>", lambda e: self._display_preview_image())

        tk.Frame(right_panel, bg=BORDER_CARD, height=1).pack(fill="x")
        action_bar = tk.Frame(right_panel, bg=BG_SIDEBAR, height=62, padx=18)
        action_bar.pack(fill="x")
        action_bar.pack_propagate(False)

        self.status_label = tk.Label(
            action_bar,
            text="Shortcut: Ctrl+C Copy  |  Ctrl+S Save PNG  |  Esc Tutup",
            font=("Segoe UI", 9),
            bg=BG_SIDEBAR,
            fg=FG_SECONDARY,
        )
        self.status_label.pack(side="left", pady=18)

        btn_save = tk.Button(
            action_bar,
            text="  Simpan PNG...  ",
            font=("Segoe UI", 10, "bold"),
            bg=ACCENT_GREEN,
            fg="#ffffff",
            activebackground=ACCENT_GREEN_HOVER,
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            pady=7,
            cursor="hand2",
            command=self._on_save,
        )
        btn_save.pack(side="right", padx=(8, 0), pady=13)

        btn_copy = tk.Button(
            action_bar,
            text="  Salin ke Clipboard  ",
            font=("Segoe UI", 10, "bold"),
            bg=ACCENT_BLUE,
            fg="#ffffff",
            activebackground=ACCENT_BLUE_HOVER,
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            pady=7,
            cursor="hand2",
            command=self._on_copy,
        )
        btn_copy.pack(side="right", pady=13)

    def _section_card(self, parent, title):
        wrapper = tk.Frame(parent, bg=BG_SIDEBAR)
        wrapper.pack(fill="x", pady=(0, 10))

        tk.Label(
            wrapper,
            text=title.upper(),
            font=("Segoe UI", 8, "bold"),
            bg=BG_SIDEBAR,
            fg=FG_SECONDARY,
        ).pack(anchor="w", pady=(0, 4))

        card = tk.Frame(
            wrapper,
            bg=BG_CARD,
            highlightbackground=BORDER_CARD,
            highlightthickness=1,
            padx=10,
            pady=9,
        )
        card.pack(fill="x")
        return card

    def _add_labeled_combo(self, parent, label_text, variable, values, on_change=None):
        row = tk.Frame(parent, bg=BG_CARD)
        row.pack(fill="x", pady=3)
        tk.Label(
            row, text=label_text, font=("Segoe UI", 9), bg=BG_CARD, fg=FG_PRIMARY
        ).pack(side="left")

        cb = ttk.Combobox(
            row,
            textvariable=variable,
            values=list(values),
            state="readonly",
            width=21,
            style="Studio.TCombobox",
        )
        cb.pack(side="right")
        cb.bind(
            "<<ComboboxSelected>>",
            lambda e: (on_change() if on_change else self._schedule_render()),
        )
        return cb

    def _add_slider_row(self, parent, label_text, variable, from_val, to_val, step=1, fmt="{}"):
        row = tk.Frame(parent, bg=BG_CARD)
        row.pack(fill="x", pady=3)

        top = tk.Frame(row, bg=BG_CARD)
        top.pack(fill="x")
        tk.Label(
            top, text=label_text, font=("Segoe UI", 9), bg=BG_CARD, fg=FG_PRIMARY
        ).pack(side="left")
        val_lbl = tk.Label(
            top,
            text=fmt.format(variable.get()),
            font=("Segoe UI", 9, "bold"),
            bg=BG_CARD,
            fg=ACCENT_BLUE,
        )
        val_lbl.pack(side="right")

        def _on_slide(val):
            v = float(val) if isinstance(variable, tk.DoubleVar) else int(round(float(val)))
            if isinstance(variable, tk.DoubleVar):
                v = round(v, 2)
            variable.set(v)
            val_lbl.config(text=fmt.format(v))
            self._schedule_render()

        scale = tk.Scale(
            row,
            from_=from_val,
            to=to_val,
            resolution=step,
            orient="horizontal",
            showvalue=False,
            bg=BG_CARD,
            fg=FG_PRIMARY,
            troughcolor=BG_INPUT,
            activebackground=ACCENT_BLUE,
            highlightthickness=0,
            bd=0,
            sliderlength=14,
            width=6,
            command=_on_slide,
        )
        scale.set(variable.get())
        scale.pack(fill="x", pady=(2, 0))
        self._slider_registry.append((variable, scale, val_lbl, fmt))
        return scale, val_lbl

    def _add_checkbox(self, parent, text, variable, on_change=None):
        cb = tk.Checkbutton(
            parent,
            text=text,
            variable=variable,
            font=("Segoe UI", 9),
            bg=BG_CARD,
            fg=FG_PRIMARY,
            selectcolor=BG_INPUT,
            activebackground=BG_CARD,
            activeforeground=FG_PRIMARY,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
            command=on_change if on_change else self._schedule_render,
        )
        cb.pack(anchor="w", pady=2)
        return cb

    def _build_sidebar_sections(self, parent):
        # 1. QUICK PRESETS
        c_preset = self._section_card(parent, "Quick Presets")
        preset_names = ["Custom"] + list(QUICK_PRESETS.keys())
        self._add_labeled_combo(
            c_preset, "Gaya Cepat", self.var_preset, preset_names, on_change=self._apply_quick_preset
        )

        # 2. TEMA & BACKGROUND
        c_theme = self._section_card(parent, "Tema & Background")
        self._add_labeled_combo(
            c_theme, "Tema Kode", self.var_theme, list(CODE_THEMES.keys())
        )
        self._add_labeled_combo(
            c_theme,
            "Background",
            self.var_bg_preset,
            list(BACKGROUND_PRESETS.keys()),
            on_change=self._on_bg_preset_changed,
        )

        self.custom_color_frame = tk.Frame(c_theme, bg=BG_CARD)
        self.custom_color_frame.pack(fill="x", pady=(4, 2))

        self.btn_c1 = tk.Button(
            self.custom_color_frame,
            text="Warna 1",
            font=("Segoe UI", 8, "bold"),
            bg=self.var_custom_c1.get(),
            fg="#ffffff",
            relief="flat",
            bd=0,
            padx=8,
            pady=3,
            cursor="hand2",
            command=lambda: self._pick_custom_color(1),
        )
        self.btn_c1.pack(side="left", expand=True, fill="x", padx=(0, 3))

        self.btn_c2 = tk.Button(
            self.custom_color_frame,
            text="Warna 2",
            font=("Segoe UI", 8, "bold"),
            bg=self.var_custom_c2.get(),
            fg="#ffffff",
            relief="flat",
            bd=0,
            padx=8,
            pady=3,
            cursor="hand2",
            command=lambda: self._pick_custom_color(2),
        )
        self.btn_c2.pack(side="left", expand=True, fill="x", padx=(3, 0))

        self._add_labeled_combo(
            c_theme, "Arah Gradien", self.var_grad_angle, ["diagonal", "horizontal", "vertical"]
        )
        self._update_custom_color_visibility()

        # 3. WINDOW & JUDUL
        c_win = self._section_card(parent, "Window & Header")
        self._add_labeled_combo(
            c_win,
            "Tombol Window",
            self.var_win_ctrl,
            ["filled", "outline", "gray", "win11", "none"],
        )
        self._add_checkbox(c_win, "Tampilkan Judul File", self.var_show_title)

        title_row = tk.Frame(c_win, bg=BG_CARD)
        title_row.pack(fill="x", pady=(3, 0))
        tk.Label(
            title_row, text="Judul", font=("Segoe UI", 9), bg=BG_CARD, fg=FG_PRIMARY
        ).pack(side="left")
        ent_title = tk.Entry(
            title_row,
            textvariable=self.var_title,
            font=("Segoe UI", 9),
            bg=BG_INPUT,
            fg=FG_PRIMARY,
            insertbackground=FG_PRIMARY,
            relief="flat",
            bd=4,
            width=20,
        )
        ent_title.pack(side="right")
        ent_title.bind("<KeyRelease>", lambda e: self._schedule_render())

        # 4. TIPOGRAFI & SPASI
        c_typo = self._section_card(parent, "Tipografi & Ukuran")
        self._add_labeled_combo(
            c_typo, "Font Kode", self.var_font_family, list(FONT_FAMILIES.keys())
        )
        self._add_slider_row(c_typo, "Ukuran Font", self.var_font_size, 11, 28, 1, "{} px")
        self._add_slider_row(c_typo, "Spasi Baris", self.var_line_spacing, 1.15, 2.0, 0.05, "{:.2f}x")
        self.scale_pad_x, self.lbl_pad_x = self._add_slider_row(
            c_typo, "Padding Horizontal", self.var_pad_x, 0, 120, 4, "{} px"
        )
        self.scale_pad_y, self.lbl_pad_y = self._add_slider_row(
            c_typo, "Padding Vertikal", self.var_pad_y, 0, 120, 4, "{} px"
        )
        self._add_slider_row(c_typo, "Sudut Melengkung", self.var_radius, 0, 28, 2, "{} px")

        # 5. FITUR KODE & EFEK
        c_feat = self._section_card(parent, "Opsi Tampilan")
        self._add_checkbox(c_feat, "Nomor Baris (Line Numbers)", self.var_line_nums)

        ln_row = tk.Frame(c_feat, bg=BG_CARD)
        ln_row.pack(fill="x", pady=2)
        tk.Label(
            ln_row, text="Mulai Baris Ke-", font=("Segoe UI", 9), bg=BG_CARD, fg=FG_PRIMARY
        ).pack(side="left")
        sp_line = tk.Spinbox(
            ln_row,
            from_=1,
            to=99999,
            textvariable=self.var_start_line,
            width=7,
            font=("Segoe UI", 9),
            bg=BG_INPUT,
            fg=FG_PRIMARY,
            buttonbackground=BG_HOVER,
            relief="flat",
            bd=3,
            command=self._schedule_render,
        )
        sp_line.pack(side="right")
        sp_line.bind("<KeyRelease>", lambda e: self._schedule_render())

        self._add_checkbox(c_feat, "Rapikan Indentasi (Auto-Dedent)", self.var_dedent)
        self._add_checkbox(
            c_feat,
            "Drop Shadow (Bayangan)",
            self.var_shadow,
            on_change=self._on_shadow_toggled,
        )
        self._add_checkbox(c_feat, "Glassmorphism Rim (Border Halus)", self.var_glass_rim)

        hl_row = tk.Frame(c_feat, bg=BG_CARD)
        hl_row.pack(fill="x", pady=(4, 2))
        tk.Label(
            hl_row, text="Sorot Baris", font=("Segoe UI", 9), bg=BG_CARD, fg=FG_PRIMARY
        ).pack(side="left")
        ent_hl = tk.Entry(
            hl_row,
            textvariable=self.var_highlight_lines,
            font=("Segoe UI", 9),
            bg=BG_INPUT,
            fg=FG_PRIMARY,
            insertbackground=FG_PRIMARY,
            relief="flat",
            bd=4,
            width=15,
        )
        ent_hl.pack(side="right")
        ent_hl.bind("<KeyRelease>", lambda e: self._schedule_render())
        tk.Label(
            c_feat,
            text="Contoh sorot baris: 2, 5-7",
            font=("Segoe UI", 7),
            bg=BG_CARD,
            fg=FG_SECONDARY,
        ).pack(anchor="e")

        self._add_checkbox(c_feat, "Tampilkan Watermark", self.var_show_watermark)
        wm_row = tk.Frame(c_feat, bg=BG_CARD)
        wm_row.pack(fill="x", pady=(2, 2))
        tk.Label(
            wm_row, text="Teks Watermark", font=("Segoe UI", 9), bg=BG_CARD, fg=FG_PRIMARY
        ).pack(side="left")
        ent_wm = tk.Entry(
            wm_row,
            textvariable=self.var_watermark,
            font=("Segoe UI", 9),
            bg=BG_INPUT,
            fg=FG_PRIMARY,
            insertbackground=FG_PRIMARY,
            relief="flat",
            bd=4,
            width=17,
        )
        ent_wm.pack(side="right")
        ent_wm.bind("<KeyRelease>", lambda e: self._schedule_render())

        scale_row = tk.Frame(c_feat, bg=BG_CARD)
        scale_row.pack(fill="x", pady=(6, 0))
        tk.Label(
            scale_row, text="Resolusi Ekspor", font=("Segoe UI", 9), bg=BG_CARD, fg=FG_PRIMARY
        ).pack(side="left")
        for s_val, s_txt in [(1, "1x"), (2, "2x HD"), (3, "3x 4K")]:
            rb = tk.Radiobutton(
                scale_row,
                text=s_txt,
                variable=self.var_scale,
                value=s_val,
                font=("Segoe UI", 8, "bold"),
                bg=BG_CARD,
                fg=FG_PRIMARY,
                selectcolor=BG_INPUT,
                activebackground=BG_CARD,
                activeforeground=FG_PRIMARY,
                highlightthickness=0,
                bd=0,
                cursor="hand2",
                command=self._schedule_render,
            )
            rb.pack(side="right", padx=2)

    def _sync_shadow_padding_constraints(self):
        """Enforce minimum padding matching shadow spread when shadow is enabled."""
        if self.var_shadow.get():
            self.scale_pad_x.config(from_=SHADOW_MIN_PAD_X)
            self.scale_pad_y.config(from_=SHADOW_MIN_PAD_Y)

            if self.var_pad_x.get() < SHADOW_MIN_PAD_X:
                self.var_pad_x.set(SHADOW_MIN_PAD_X)
            self.scale_pad_x.set(self.var_pad_x.get())
            self.lbl_pad_x.config(text=f"{self.var_pad_x.get()} px")

            if self.var_pad_y.get() < SHADOW_MIN_PAD_Y:
                self.var_pad_y.set(SHADOW_MIN_PAD_Y)
            self.scale_pad_y.set(self.var_pad_y.get())
            self.lbl_pad_y.config(text=f"{self.var_pad_y.get()} px")
        else:
            self.scale_pad_x.config(from_=0)
            self.scale_pad_y.config(from_=0)
            self.scale_pad_x.set(self.var_pad_x.get())
            self.lbl_pad_x.config(text=f"{self.var_pad_x.get()} px")
            self.scale_pad_y.set(self.var_pad_y.get())
            self.lbl_pad_y.config(text=f"{self.var_pad_y.get()} px")

    def _on_shadow_toggled(self):
        self._sync_shadow_padding_constraints()
        self._schedule_render()

    def _on_bg_preset_changed(self):
        self._update_custom_color_visibility()
        self._schedule_render()

    def _update_custom_color_visibility(self):
        preset_name = self.var_bg_preset.get()
        spec = BACKGROUND_PRESETS.get(preset_name, ("gradient", "#ff6b6b", "#feca57"))
        mode = spec[0]
        if mode == "custom_gradient":
            self.btn_c1.config(state="normal", bg=self.var_custom_c1.get())
            self.btn_c2.config(state="normal", bg=self.var_custom_c2.get())
        elif mode == "custom_solid":
            self.btn_c1.config(state="normal", bg=self.var_custom_c1.get())
            self.btn_c2.config(state="disabled", bg="#2b303c")
        else:
            self.btn_c1.config(state="disabled", bg="#2b303c")
            self.btn_c2.config(state="disabled", bg="#2b303c")

    def _pick_custom_color(self, idx):
        current = self.var_custom_c1.get() if idx == 1 else self.var_custom_c2.get()
        chosen = colorchooser.askcolor(color=current, title=f"Pilih Warna {idx}", parent=self)
        if chosen and chosen[1]:
            if idx == 1:
                self.var_custom_c1.set(chosen[1])
                self.btn_c1.config(bg=chosen[1])
            else:
                self.var_custom_c2.set(chosen[1])
                self.btn_c2.config(bg=chosen[1])
            self._schedule_render()

    def _apply_quick_preset(self):
        name = self.var_preset.get()
        self._suspend_custom_tracking = True
        try:
            if name == "Custom":
                if not self._restore_custom_profile():
                    return
                self._sync_shadow_padding_constraints()
                self._refresh_slider_widgets()
                self._update_custom_color_visibility()
                self._schedule_render()
                return
            self._apply_quick_preset_values(name)
        finally:
            self._suspend_custom_tracking = False

    def _apply_quick_preset_values(self, name):
        cfg = QUICK_PRESETS.get(name)
        if not cfg:
            return
        if cfg["theme"] in CODE_THEMES:
            self.var_theme.set(cfg["theme"])
        if cfg["bg_preset"] in BACKGROUND_PRESETS:
            self.var_bg_preset.set(cfg["bg_preset"])
        self.var_win_ctrl.set(cfg["win_ctrl"])
        self.var_shadow.set(cfg["shadow"])
        self.var_glass_rim.set(cfg["glass_rim"])
        self.var_pad_x.set(cfg["pad_x"])
        self.var_pad_y.set(cfg["pad_y"])
        self.var_radius.set(cfg["radius"])
        self._sync_shadow_padding_constraints()
        self._update_custom_color_visibility()
        self._schedule_render()

    def _reset_defaults(self):
        self.var_preset.set("Custom")
        self.var_theme.set(self._default_theme_name())
        self.var_bg_preset.set(self._default_bg_name())
        self.var_grad_angle.set("diagonal")
        self.var_win_ctrl.set("filled")
        self.var_show_title.set(True)
        self.var_title.set(self.initial_title)
        self.var_font_family.set("Auto (Best Monospace)")
        self.var_font_size.set(16)
        self.var_line_spacing.set(1.48)
        self.var_pad_x.set(48)
        self.var_pad_y.set(48)
        self.var_radius.set(14)
        self.var_line_nums.set(True)
        self.var_start_line.set(self.initial_start_line)
        self.var_dedent.set(True)
        self.var_shadow.set(True)
        self.var_glass_rim.set(True)
        self.var_highlight_lines.set("")
        self.var_show_watermark.set(True)
        self.var_watermark.set(DEFAULT_WATERMARK_TEXT)
        self.var_scale.set(2)
        self._zoom_mode = "fit"
        self._sync_shadow_padding_constraints()
        self._update_custom_color_visibility()
        self._schedule_render()

    def _schedule_render(self, delay_ms=160):
        if self._render_after_id is not None:
            self.after_cancel(self._render_after_id)
        self._render_after_id = self.after(delay_ms, self._render_now)

    def _get_bg_params(self):
        preset_name = self.var_bg_preset.get()
        spec = BACKGROUND_PRESETS.get(preset_name, ("gradient", "#ff6b6b", "#feca57"))
        mode = spec[0]
        if mode == "custom_gradient":
            return "gradient", self.var_custom_c1.get(), self.var_custom_c2.get()
        if mode == "custom_solid":
            return "solid", self.var_custom_c1.get(), None
        return mode, spec[1], spec[2]

    def _build_render_kwargs(self, target_scale):
        default_theme = next(iter(CODE_THEMES.values()))
        theme = CODE_THEMES.get(self.var_theme.get(), default_theme)
        bg_mode, c1, c2 = self._get_bg_params()

        try:
            start_ln = int(self.var_start_line.get())
        except Exception:
            start_ln = 1

        watermark_value = (
            self.var_watermark.get().strip() if self.var_show_watermark.get() else ""
        )

        return dict(
            code_text=self.code_text,
            theme=theme,
            bg_mode=bg_mode,
            bg_color1=c1,
            bg_color2=c2,
            gradient_angle=self.var_grad_angle.get(),
            window_title=self.var_title.get(),
            show_title=self.var_show_title.get(),
            window_controls=self.var_win_ctrl.get(),
            show_line_numbers=self.var_line_nums.get(),
            start_line_number=start_ln,
            auto_dedent=self.var_dedent.get(),
            tab_width=int(self.var_tab_width.get()),
            font_family=self.var_font_family.get(),
            font_size=int(self.var_font_size.get()),
            line_spacing=float(self.var_line_spacing.get()),
            padding_x=int(self.var_pad_x.get()),
            padding_y=int(self.var_pad_y.get()),
            corner_radius=int(self.var_radius.get()),
            show_shadow=self.var_shadow.get(),
            glass_rim=self.var_glass_rim.get(),
            highlight_lines_spec=self.var_highlight_lines.get(),
            scale=int(target_scale),
            watermark=watermark_value,
        )

    def _render_now(self):
        self._render_after_id = None
        self._render_generation += 1
        gen = self._render_generation
        params = self._build_render_kwargs(target_scale=1)

        def _worker():
            if gen != self._render_generation:
                return
            img = render_codesnap(**params)
            if gen != self._render_generation:
                return
            try:
                self.after(0, lambda: self._apply_rendered_preview(gen, img))
            except tk.TclError:
                pass

        threading.Thread(target=_worker, daemon=True).start()

    def _apply_rendered_preview(self, gen, img):
        if gen != self._render_generation or not self.winfo_exists():
            return
        self.rendered_image = img
        self._display_preview_image()

    def _render_export_image(self):
        export_scale = int(self.var_scale.get())
        if export_scale == 1 and self.rendered_image is not None:
            return self.rendered_image
        params = self._build_render_kwargs(target_scale=export_scale)
        return render_codesnap(**params)

    def _set_zoom(self, mode):
        self._zoom_mode = mode
        self._display_preview_image()

    def _step_zoom(self, delta):
        if self.rendered_image is None:
            return
        if self._zoom_mode == "fit":
            cw = max(100, self.preview_canvas.winfo_width() - 24)
            ch = max(100, self.preview_canvas.winfo_height() - 24)
            iw, ih = self.rendered_image.size
            cur = min(cw / float(iw), ch / float(ih), 1.0)
        else:
            cur = float(self._zoom_mode)
        self._zoom_mode = max(0.2, min(2.0, round(cur + delta, 2)))
        self._display_preview_image()

    def _display_preview_image(self):
        if self.rendered_image is None:
            return

        cw = max(100, self.preview_canvas.winfo_width())
        ch = max(100, self.preview_canvas.winfo_height())
        iw, ih = self.rendered_image.size

        if self._zoom_mode == "fit":
            margin = 24
            ratio = min((cw - margin) / float(iw), (ch - margin) / float(ih), 1.0)
            ratio = max(0.1, ratio)
        else:
            ratio = float(self._zoom_mode)

        disp_w = max(1, int(iw * ratio))
        disp_h = max(1, int(ih * ratio))

        if (disp_w, disp_h) == (iw, ih):
            scaled_img = self.rendered_image
        else:
            scaled_img = self.rendered_image.resize((disp_w, disp_h), Image.Resampling.BILINEAR)

        bg_mode, _, _ = self._get_bg_params()
        if bg_mode == "transparent":
            checker = _create_checkerboard(disp_w, disp_h, cell=12)
            preview_comp = Image.alpha_composite(checker, scaled_img)
        else:
            preview_comp = scaled_img

        self.preview_tk_image = ImageTk.PhotoImage(preview_comp)
        self.preview_canvas.delete("all")
        self.preview_canvas.create_image(
            cw // 2, ch // 2, image=self.preview_tk_image, anchor="center"
        )

        export_scale = int(self.var_scale.get())
        out_w = iw * export_scale
        out_h = ih * export_scale
        pct = int(round(ratio * 100))
        self.info_label.config(
            text=f"Output: {out_w} x {out_h} px ({export_scale}x)   |   Zoom: {pct}%"
        )

    def _on_copy(self):
        self.status_label.config(text="Merender resolusi penuh...", fg=ACCENT_BLUE)
        self.update_idletasks()
        self._save_options()
        export_img = self._render_export_image()
        ok, msg = copy_image_to_clipboard(export_img)
        if ok:
            self.status_label.config(text=f"Berhasil! {msg}", fg=ACCENT_GREEN)
        else:
            self.status_label.config(text=f"Gagal menyalin: {msg}", fg="#f87171")
            messagebox.showwarning("Clipboard Error", msg, parent=self)

    def _on_save(self):
        self._save_options()
        base_name = os.path.splitext(os.path.basename(self.var_title.get().strip() or "snippet"))[0]
        default_file = f"{base_name}_codesnap.png"

        filepath = filedialog.asksaveasfilename(
            parent=self,
            title="Simpan Gambar CodeSnap",
            initialfile=default_file,
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png")],
        )
        if not filepath:
            return

        self.status_label.config(text="Merender & menyimpan PNG...", fg=ACCENT_BLUE)
        self.update_idletasks()

        try:
            export_img = self._render_export_image()
            export_img.save(filepath, format="PNG", optimize=True)
            self.status_label.config(
                text=f"Tersimpan: {os.path.basename(filepath)}", fg=ACCENT_GREEN
            )
        except Exception as exc:
            messagebox.showerror("Gagal Menyimpan", str(exc), parent=self)