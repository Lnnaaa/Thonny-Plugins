import tkinter as tk
import ast
from thonny import get_workbench

class RealtimeLinter:
    def __init__(self):
        self.editors = set()
        get_workbench().after(1000, self.check_loop)

    def check_loop(self):
        """Memeriksa apakah ada tab editor baru yang terbuka."""
        try:
            notebook = get_workbench().get_editor_notebook()
            if notebook:
                self.editors = {e for e in self.editors if e.winfo_exists()}
                
                for editor in notebook.winfo_children():
                    if editor not in self.editors and hasattr(editor, "get_text_widget"):
                        self.attach_listener(editor)
                        self.editors.add(editor)
        except Exception:
            pass 
        get_workbench().after(1000, self.check_loop)

    def attach_listener(self, editor):
        """Memasang pemantau ketikan ke widget teks menggunakan KeyRelease."""
        text_widget = editor.get_text_widget()
        
        text_widget.tag_configure("realtime_error", underline=True, underlinefg="#E51400", foreground="#E51400")
        text_widget._linter_timer = None
        
        # PERBAIKAN: Menggunakan <KeyRelease> agar tidak merusak sistem Save Thonny
        text_widget.bind("<KeyRelease>", lambda event, e=editor: self.on_text_modified(e))

    def on_text_modified(self, editor):
        """Dipanggil setiap kali tombol keyboard dilepas (saat mengetik)."""
        text_widget = editor.get_text_widget()
        
        # HAPUS BARIS INI (yang tadinya membuat bug tidak bisa save):
        # text_widget.edit_modified(False)
        
        if getattr(text_widget, "_linter_timer", None) is not None:
            text_widget.after_cancel(text_widget._linter_timer)
            
        text_widget._linter_timer = text_widget.after(500, lambda: self.lint_code(editor))

    def lint_code(self, editor):
        """Mengecek syntax kode menggunakan module AST bawaan Python."""
        text_widget = editor.get_text_widget()
        if not text_widget.winfo_exists():
            return

        text_widget.tag_remove("realtime_error", "1.0", tk.END)
        try:
            from thonnycontrib.suite.registry import is_enabled
        except ImportError:
            is_enabled = None
        if is_enabled is not None and not is_enabled("thonny_linter"):
            return
        
        source_code = text_widget.get("1.0", "end-1c")
        if not source_code.strip():
            return

        try:
            ast.parse(source_code)
        except SyntaxError as e:
            error_line = e.lineno
            col_start = (e.offset - 1) if getattr(e, 'offset', None) is not None else 0
            col_start = max(0, col_start)
            
            start_index = f"{error_line}.{col_start}"
            end_index = f"{error_line}.end"
            
            text_widget.tag_add("realtime_error", start_index, end_index)
            
        except Exception:
            pass

def load_plugin():
    RealtimeLinter()