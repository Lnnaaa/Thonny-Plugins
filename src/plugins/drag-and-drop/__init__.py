"""Plugin Thonny (satu file): drag and drop file dari File Explorer ke Thonny.

Butuh paket tkinterdnd2 di lingkungan Python milik Thonny:
Tools -> Manage packages -> cari "tkinterdnd2" -> Install.
Setelah terpasang, restart Thonny. Cek status lewat Tools -> Status Drag & Drop.
"""
import logging
import os
import traceback
from tkinter import messagebox

from thonny import get_workbench

logger = logging.getLogger(__name__)

_state = {"ok": False, "error": None, "registered": set(), "started": False}
RESCAN_MS = 2000


def _open_paths(paths):
    notebook = get_workbench().get_editor_notebook()
    for path in paths:
        path = os.path.normpath(path)
        if not os.path.isfile(path):
            continue  # folder diabaikan
        try:
            notebook.show_file(path)
        except Exception as e:
            logger.exception("Gagal membuka %s", path)
            messagebox.showerror("Drag & Drop", "Tidak bisa membuka:\n%s\n\n%s" % (path, e))


def _register_tree(wb, widget, command):
    """Daftarkan widget ini dan semua turunannya sebagai drop target."""
    key = str(widget)
    if key not in _state["registered"]:
        try:
            wb.tk.call("tkdnd::drop_target", "register", key, "DND_Files")
            wb.tk.call("bind", key, "<<Drop>>", command + " %D")
            _state["registered"].add(key)
        except Exception:
            pass
    try:
        for child in widget.winfo_children():
            _register_tree(wb, child, command)
    except Exception:
        pass


def _start(event=None):
    if _state["started"]:
        return
    _state["started"] = True
    wb = get_workbench()

    try:
        from tkinterdnd2 import TkinterDnD

        TkinterDnD._require(wb)  # muat library tkdnd ke interpreter Tcl
    except Exception:
        _state["error"] = traceback.format_exc()
        logger.exception("tkinterdnd2 gagal dimuat")
        return

    def on_drop(data):
        try:
            _open_paths(wb.tk.splitlist(data))
        except Exception:
            logger.exception("Error saat menangani drop")
        return "copy"

    command = wb.register(on_drop)

    def rescan():
        # widget baru (tab editor baru, dll.) ikut didaftarkan
        _register_tree(wb, wb, command)
        wb.after(RESCAN_MS, rescan)

    rescan()
    _state["ok"] = True


def _show_status():
    if _state["ok"]:
        messagebox.showinfo(
            "Drag & Drop",
            "Aktif. %d widget terdaftar sebagai drop target." % len(_state["registered"]),
        )
    else:
        messagebox.showerror(
            "Drag & Drop",
            "Tidak aktif.\n\n" + (_state["error"] or "Plugin belum sempat dijalankan."),
        )


def load_plugin():
    wb = get_workbench()
    wb.add_command(
        command_id="dragdrop_status",
        menu_name="tools",
        command_label="Status Drag & Drop",
        handler=_show_status,
        group=100,
    )
    wb.bind("WorkbenchReady", _start, True)
    wb.after(1500, _start)  # cadangan jika event WorkbenchReady terlewat