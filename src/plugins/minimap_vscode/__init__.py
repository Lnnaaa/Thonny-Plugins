import tkinter as tk
import tkinter.font as tkfont
from thonny import get_workbench
import re

# ==========================================================
# PENGATURAN DEFAULT (Disimpan Permanen oleh Thonny)
# ==========================================================
MINIMAP_PIXEL_WIDTH = 150       # Lebar minimap dalam PIXEL
HIGHLIGHT_OPACITY = 0.15        # Transparansi area yang terlihat
# ==========================================================

class MinimapContainer(tk.Frame):
    def __init__(self, master, editor):
        super().__init__(master, width=MINIMAP_PIXEL_WIDTH)
        self.pack_propagate(False) 
        
        self.editor = editor
        self.main_text = editor.get_text_widget()
        self.is_hovered = False
        
        try: self.last_editor_font = get_workbench().get_option("view.editor_font_size")
        except: self.last_editor_font = 13
            
        self.internal_zoom = float(get_workbench().get_option("minimap.zoom", 2.0))
        self.minimap_font = tkfont.Font(family="Courier", size=max(1, int(round(self.internal_zoom))))
        
        self.minimap_text = tk.Text(
            self, 
            font=self.minimap_font,
            state=tk.DISABLED,
            wrap=tk.NONE,
            cursor="sb_v_double_arrow",
            borderwidth=0,
            highlightthickness=0
        )
        self.minimap_text.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Binding Mouse
        self.minimap_text.bind("<Button-1>", self.on_click_drag)
        self.minimap_text.bind("<B1-Motion>", self.on_click_drag)
        self.minimap_text.bind("<Control-MouseWheel>", self.on_zoom)
        self.minimap_text.bind("<Control-Button-4>", self.on_zoom)
        self.minimap_text.bind("<Control-Button-5>", self.on_zoom)
        self.minimap_text.bind("<MouseWheel>", self.on_scroll)
        self.minimap_text.bind("<Button-4>", self.on_scroll)
        self.minimap_text.bind("<Button-5>", self.on_scroll)
        self.minimap_text.bind("<Enter>", self.on_enter)
        self.minimap_text.bind("<Leave>", self.on_leave)

        # Context Menu (Klik Kanan)
        self.setup_context_menu()

        self.last_text = ""
        self.last_sel = None
        self.tag_sync_counter = 0
        
        self.sync_ui_loop()
        self.sync_data_loop()

    def setup_context_menu(self):
        """Membuat menu klik kanan untuk konfigurasi Minimap."""
        self.menu = tk.Menu(self.minimap_text, tearoff=0)
        
        self.var_render_chars = tk.BooleanVar(value=get_workbench().get_option("minimap.render_characters", True))
        self.var_hover_only = tk.BooleanVar(value=get_workbench().get_option("minimap.hover_only", True))
        
        self.menu.add_checkbutton(label="Render Characters", variable=self.var_render_chars, command=self.toggle_settings)
        self.menu.add_checkbutton(label="Highlight Hover Only", variable=self.var_hover_only, command=self.toggle_settings)
        self.menu.add_separator()
        self.menu.add_command(label="Zoom In", command=lambda: self.adjust_zoom(0.5))
        self.menu.add_command(label="Zoom Out", command=lambda: self.adjust_zoom(-0.5))
        self.menu.add_command(label="Reset Zoom", command=lambda: self.adjust_zoom(0, reset=True))
        
        # Bind Klik Kanan (Mac & Windows/Linux)
        self.minimap_text.bind("<Button-3>", self.show_context_menu)
        if tk.Misc._windowingsystem == "aqua":
            self.minimap_text.bind("<Button-2>", self.show_context_menu)
            self.minimap_text.bind("<Control-Button-1>", self.show_context_menu)

    def show_context_menu(self, event):
        self.menu.tk_popup(event.x_root, event.y_root)

    def toggle_settings(self):
        """Menyimpan pengaturan saat opsi diklik dari context menu."""
        get_workbench().set_option("minimap.render_characters", self.var_render_chars.get())
        get_workbench().set_option("minimap.hover_only", self.var_hover_only.get())
        self.last_text = ""  # Force data resync

    def adjust_zoom(self, delta, reset=False):
        """Mengatur zoom dari klik kanan."""
        if reset:
            self.internal_zoom = 2.0
        else:
            self.internal_zoom += delta
            
        self.internal_zoom = max(1.0, min(12.0, self.internal_zoom))
        get_workbench().set_option("minimap.zoom", self.internal_zoom)
        self.minimap_font.configure(size=max(1, int(round(self.internal_zoom))))

    def on_enter(self, event): self.is_hovered = True
    def on_leave(self, event): self.is_hovered = False

    def sync_data_loop(self):
        """Mensinkronkan Teks Utama dengan Minimap (Termasuk Mode Block/Render Characters)."""
        if not self.main_text.winfo_exists(): return
            
        try:
            current_text = self.main_text.get("1.0", "end-1c")
            
            # FITUR: Render Characters Toggle
            # Mengubah semua karakter huruf menjadi balok kotak (█) jika Render Characters = False
            if not get_workbench().get_option("minimap.render_characters", True):
                current_text = re.sub(r'[^\s]', '█', current_text)
                
            text_changed = (current_text != self.last_text)
            
            if text_changed:
                self.minimap_text.config(state=tk.NORMAL)
                current_scroll = self.minimap_text.yview()
                self.minimap_text.delete("1.0", tk.END)
                self.minimap_text.insert("1.0", current_text)
                self.minimap_text.yview_moveto(current_scroll[0])
                self.minimap_text.config(state=tk.DISABLED)
                self.last_text = current_text
            
            # Mempercepat sync jika posisi SELEKSI berubah
            current_sel = self.main_text.tag_ranges("sel")
            self.tag_sync_counter += 1
            if text_changed or self.tag_sync_counter >= 3 or current_sel != self.last_sel:
                self.tag_sync_counter = 0
                self.sync_colors()
                self.last_sel = current_sel
                
        except Exception: pass
        self.after(300, self.sync_data_loop)

    def sync_colors(self):
        """Mensinkronkan Warna (Termasuk Error, Selection, dan Search Highlight seperti VSCode)."""
        main_bg = self.main_text.cget("background")
        is_dark = self.is_dark_theme(main_bg)
        
        for tag in self.minimap_text.tag_names():
            if tag != "visible_block":
                self.minimap_text.tag_remove(tag, "1.0", tk.END)
            
        for tag in self.main_text.tag_names():
            if tag == "visible_block":
                continue
                
            # Hindari crash dengan tag seleksi asli Tkinter
            target_tag = "minimap_sel" if tag == "sel" else tag
            
            bg = ""
            fg = ""
            
            # Tangkap Warna Asli
            try: fg = str(self.main_text.tag_cget(tag, "foreground"))
            except: pass
            try: bg = str(self.main_text.tag_cget(tag, "background"))
            except: pass
            
            # FITUR VSCODE: Tangkap Error / Garis Bawah
            try: ul = str(self.main_text.tag_cget(tag, "underlinefg"))
            except: ul = ""

            # Mapping Warna Spesifik ala VSCode
            if tag == "sel":
                bg = "#264F78" if is_dark else "#ADD6FF"
                fg = ""
            elif tag == "found":
                bg = "#515C6A" if is_dark else "#F6B94D"
            elif ul or "error" in tag.lower() or "warn" in tag.lower():
                bg = "#D16969" if is_dark else "#E51400"
                fg = "#FFFFFF"

            if fg or bg:
                if fg: self.minimap_text.tag_configure(target_tag, foreground=fg)
                if bg: self.minimap_text.tag_configure(target_tag, background=bg)
                
                ranges = self.main_text.tag_ranges(tag)
                if ranges:
                    self.minimap_text.tag_add(target_tag, *ranges)

        self.minimap_text.tag_raise("visible_block")

    def is_dark_theme(self, bg_color):
        try:
            r, g, b = self.winfo_rgb(bg_color)
            return ((0.299 * r + 0.587 * g + 0.114 * b) / 65535) < 0.5
        except: return True

    def blend_colors(self, bg_color, target_color, alpha):
        try:
            bg_r, bg_g, bg_b = self.winfo_rgb(bg_color)
            tgt_r, tgt_g, tgt_b = self.winfo_rgb(target_color)
            out_r = int((tgt_r * alpha) + (bg_r * (1.0 - alpha))) >> 8
            out_g = int((tgt_g * alpha) + (bg_g * (1.0 - alpha))) >> 8
            out_b = int((tgt_b * alpha) + (bg_b * (1.0 - alpha))) >> 8
            return f"#{out_r:02x}{out_g:02x}{out_b:02x}"
        except Exception: return "#888888"

    def sync_ui_loop(self):
        if not self.main_text.winfo_exists(): return
        try:
            # Sync Zoom 2-Arah dengan Editor Utama
            try:
                current_editor_font = get_workbench().get_option("view.editor_font_size")
                if current_editor_font != self.last_editor_font:
                    delta = current_editor_font - self.last_editor_font
                    self.internal_zoom += (delta * 0.5) 
                    self.internal_zoom = max(1.0, min(12.0, self.internal_zoom))
                    self.minimap_font.configure(size=max(1, int(round(self.internal_zoom))))
                    get_workbench().set_option("minimap.zoom", self.internal_zoom)
                    self.last_editor_font = current_editor_font
            except: pass

            bg_color = self.main_text.cget("background")
            self.configure(bg=bg_color)
            self.minimap_text.configure(bg=bg_color)
            
            target = "#ffffff" if self.is_dark_theme(bg_color) else "#000000"
            block_color = self.blend_colors(bg_color, target, HIGHLIGHT_OPACITY)
            self.minimap_text.tag_configure("visible_block", background=block_color)
            
            top_idx, bottom_idx = self.main_text.yview()
            self.minimap_text.yview_moveto(top_idx)
            
            self.minimap_text.tag_remove("visible_block", "1.0", tk.END)
            
            # Hover Toggle
            hover_only = get_workbench().get_option("minimap.hover_only", True)
            if not hover_only or getattr(self, 'is_hovered', False):
                main_top_line = self.main_text.index("@0,0").split('.')[0]
                main_bottom_line = self.main_text.index(f"@0,{self.main_text.winfo_height()}").split('.')[0]
                self.minimap_text.tag_add("visible_block", f"{main_top_line}.0", f"{main_bottom_line}.end")
            
        except Exception: pass
        self.after(50, self.sync_ui_loop)

    def on_click_drag(self, event):
        h = event.widget.winfo_height()
        if h == 0: return
        fraction = max(0.0, min(1.0, event.y / h))
        self.main_text.yview_moveto(fraction)
        return "break"

    def on_scroll(self, event):
        if event.num == 4 or getattr(event, 'delta', 0) > 0:
            self.main_text.yview_scroll(-3, "units")
        elif event.num == 5 or getattr(event, 'delta', 0) < 0:
            self.main_text.yview_scroll(3, "units")
        return "break"

    def on_zoom(self, event):
        # Meneruskan perintah Ctrl+Scroll ke Editor Utama
        try:
            current_editor_size = get_workbench().get_option("view.editor_font_size")
            if event.num == 4 or getattr(event, 'delta', 0) > 0:
                get_workbench().set_option("view.editor_font_size", current_editor_size + 1)
            elif event.num == 5 or getattr(event, 'delta', 0) < 0:
                get_workbench().set_option("view.editor_font_size", current_editor_size - 1)
        except Exception: pass
        return "break"

class MinimapPlugin:
    def __init__(self):
        self.editors_map = {}
        
        # Mendaftarkan Option Bawaan Pertama Kali
        get_workbench().set_default("view.show_minimap", True)
        get_workbench().set_default("minimap.render_characters", True)
        get_workbench().set_default("minimap.hover_only", True)
        get_workbench().set_default("minimap.zoom", 2.0)
        
        get_workbench().add_command(
            command_id="toggle_minimap",
            menu_name="view", 
            command_label="Minimap",
            flag_name="view.show_minimap",
            handler=self.update_visibility
        )
        
        get_workbench().after(1000, self.check_loop)
        
    def update_visibility(self, *args):
        is_visible = get_workbench().get_variable("view.show_minimap").get()
        for editor, container in self.editors_map.items():
            if is_visible:
                container.grid(row=0, column=1, sticky="nsew")
                editor.columnconfigure(1, weight=0, minsize=MINIMAP_PIXEL_WIDTH)
            else:
                container.grid_remove()

    def check_loop(self):
        try:
            notebook = get_workbench().get_editor_notebook()
            if notebook:
                closed_editors = [ed for ed in self.editors_map if not ed.winfo_exists()]
                for ed in closed_editors:
                    del self.editors_map[ed]
                    
                for editor in notebook.winfo_children():
                    if editor not in self.editors_map and hasattr(editor, "get_text_widget"):
                        container = MinimapContainer(editor, editor)
                        self.editors_map[editor] = container
                        self.update_visibility()
        except Exception: pass 
        get_workbench().after(1000, self.check_loop)

def load_plugin():
    MinimapPlugin()