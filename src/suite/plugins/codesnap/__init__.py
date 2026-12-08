"""Thonny CodeSnap plugin entry point (supports both Editor and Shell)."""

import os
import tkinter as tk
from thonny import get_workbench
from .ui import CodeSnapDialog


def _get_selected_or_all_text(text_widget, is_shell=False):
    if text_widget is None:
        return "", 1

    try:
        ranges = text_widget.tag_ranges("sel")
        if ranges:
            sel_start = str(ranges[0])
            sel_end = str(ranges[1])
            code_text = text_widget.get(sel_start, sel_end)
            if code_text.strip():
                start_line = int(sel_start.split(".")[0])
                return code_text, start_line
    except (tk.TclError, ValueError):
        pass

    # If nothing is selected:
    if is_shell:
        # Take the last ~35 non-empty lines from Shell so huge scrollback doesn't flood the image
        full_text = text_widget.get("1.0", "end-1c")
        lines = full_text.splitlines()
        while lines and not lines[-1].strip():
            lines.pop()
        max_lines = 35
        if len(lines) > max_lines:
            start_line = len(lines) - max_lines + 1
            return "\n".join(lines[-max_lines:]), start_line
        return "\n".join(lines), 1

    code_text = text_widget.get("1.0", "end-1c")
    return code_text, 1


def _resolve_target_widget(wb):
    """Detect whether focus is in Shell or Editor and return (widget, title, start_line, code_text)."""
    focus_w = wb.focus_get()

    # 1. Check if Shell view exists and currently has focus (or contains focused widget)
    shell_text = None
    try:
        shell_view = wb.get_view("ShellView", create=False)
        if shell_view is not None:
            shell_text = getattr(shell_view, "text", None)
    except Exception:
        shell_text = None

    if shell_text is not None and focus_w is not None:
        curr = focus_w
        while curr is not None:
            if curr == shell_text or curr == getattr(shell_view, "winfo_parent", lambda: None)():
                code_text, start_line = _get_selected_or_all_text(shell_text, is_shell=True)
                return shell_text, "Thonny Shell", start_line, code_text
            if curr == shell_view:
                code_text, start_line = _get_selected_or_all_text(shell_text, is_shell=True)
                return shell_text, "Thonny Shell", start_line, code_text
            curr = getattr(curr, "master", None)

    # 2. Fallback to current Editor tab
    editor = wb.get_editor_notebook().get_current_editor()
    if editor is not None:
        text_widget = editor.get_text_widget()
        filepath = editor.get_filename()
        title = os.path.basename(filepath) if filepath else "untitled.py"
        code_text, start_line = _get_selected_or_all_text(text_widget, is_shell=False)
        return text_widget, title, start_line, code_text

    # 3. Last fallback: Shell if no editor tab is open
    if shell_text is not None:
        code_text, start_line = _get_selected_or_all_text(shell_text, is_shell=True)
        return shell_text, "Thonny Shell", start_line, code_text

    return None, "snippet.py", 1, ""


def open_codesnap():
    from suite.registry import is_enabled
    if not is_enabled("codesnap"):
        return
    wb = get_workbench()
    text_widget, title, start_line, code_text = _resolve_target_widget(wb)

    if not code_text.strip():
        return

    dialog = CodeSnapDialog(
        parent=wb,
        code_text=code_text,
        filename=title,
        start_line=start_line,
        editor_text_widget=text_widget,
    )
    wb.wait_window(dialog)


def quick_copy_codesnap():
    from suite.registry import is_enabled
    if not is_enabled("codesnap"):
        return
    wb = get_workbench()
    text_widget, title, start_line, code_text = _resolve_target_widget(wb)

    if not code_text.strip():
        return

    from .clipboard import copy_image_to_clipboard

    dialog = CodeSnapDialog(
        parent=wb,
        code_text=code_text,
        filename=title,
        start_line=start_line,
        editor_text_widget=text_widget,
    )
    try:
        dialog.withdraw()
        dialog.update_idletasks()
        export_img = dialog._render_export_image()
        ok, msg = copy_image_to_clipboard(export_img)
        if not ok:
            from tkinter import messagebox
            messagebox.showwarning("CodeSnap Quick Copy", f"Gagal menyalin: {msg}", parent=wb)
    finally:
        dialog.destroy()


def load_plugin():
    wb = get_workbench()
    wb.add_command(
        command_id="codesnap_capture",
        menu_name="tools",
        command_label="CodeSnap Studio...",
        handler=open_codesnap,
        default_sequence="<Shift-Alt-S>",
    )
    wb.add_command(
        command_id="codesnap_quick_copy",
        menu_name="tools",
        command_label="CodeSnap Quick Copy",
        handler=quick_copy_codesnap,
        default_sequence="<Alt-s>",
        extra_sequences=["<Alt-S>"],
    )