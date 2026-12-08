import os
import shutil
import time
from tkinter import filedialog, messagebox
from thonny import get_workbench

INTERVAL_MS = 5000      # jaring pengaman, tetap berjalan di latar
DEBOUNCE_MS = 150       # jeda setelah perubahan terakhir sebelum menyimpan
HOOK_SCAN_MS = 1000     # interval memasang hook ke editor/tab baru
OPTION_NAME = "autosave.enabled"
DIR_OPTION = "autosave.recovery_dir"

DEFAULT_RECOVERY_DIR = os.path.join(os.path.expanduser("~"), ".thonny_recovery")

_SESSION_STAMP = time.strftime("%Y%m%d_%H%M%S")
_recovery_names = {}  # editor -> nama file recovery unik
_hooked = {}          # editor -> id after() yang tertunda (atau None)


# ---------- folder recovery ----------

def _recovery_dir():
    return get_workbench().get_option(DIR_OPTION) or DEFAULT_RECOVERY_DIR


def _opened_dir():
    return os.path.join(_recovery_dir(), "opened")


def _recovery_path(editor):
    name = _recovery_names.get(editor)
    if name is None:
        name = "untitled_%s_%d.py.recovery" % (_SESSION_STAMP, len(_recovery_names) + 1)
        _recovery_names[editor] = name
    return os.path.join(_recovery_dir(), name)


def _choose_recovery_dir():
    wb = get_workbench()
    current = _recovery_dir()
    initial = current if os.path.isdir(current) else os.path.expanduser("~")
    path = filedialog.askdirectory(
        parent=wb,
        title="Pilih atau buat folder recovery",
        initialdir=initial,
        mustexist=False,
    )
    if not path:
        return
    path = os.path.normpath(path)
    try:
        os.makedirs(path, exist_ok=True)
    except Exception as e:
        messagebox.showerror("Autosave", "Gagal membuat folder:\n%s" % e, parent=wb)
        return
    wb.set_option(DIR_OPTION, path)
    messagebox.showinfo(
        "Autosave",
        "Folder recovery diatur ke:\n%s\n\n"
        "File recovery yang sudah ada di folder lama tidak dipindahkan." % path,
        parent=wb,
    )


def _open_recovery_dir():
    wb = get_workbench()
    path = _recovery_dir()
    try:
        os.makedirs(path, exist_ok=True)
        os.startfile(path)
    except Exception as e:
        messagebox.showerror("Autosave", "Gagal membuka folder:\n%s" % e, parent=wb)


# ---------- simpan ----------

def _backup_unsaved(editor):
    text = editor.get_text_widget().get("1.0", "end-1c")
    if not text.strip():
        return  # jangan menimpa cadangan terakhir dengan isi kosong
    os.makedirs(_recovery_dir(), exist_ok=True)
    with open(_recovery_path(editor), "w", encoding="utf-8") as f:
        f.write(text)


def _save_editor(editor):
    try:
        if editor.get_filename():
            if editor.is_modified():
                editor.save_file(ask_filename=False)
        else:
            _backup_unsaved(editor)
    except Exception as e:
        print("autosave error:", e)


# ---------- realtime ----------

def _flush(editor):
    _hooked[editor] = None
    if get_workbench().get_option(OPTION_NAME):
        _save_editor(editor)


def _on_change(editor):
    wb = get_workbench()
    if not wb.get_option(OPTION_NAME):
        return
    pending = _hooked.get(editor)
    if pending is not None:
        wb.after_cancel(pending)
    _hooked[editor] = wb.after(DEBOUNCE_MS, lambda: _flush(editor))


def _hook_editors():
    wb = get_workbench()
    try:
        editors = list(wb.get_editor_notebook().get_all_editors())
        for editor in editors:
            if editor in _hooked:
                continue
            text = editor.get_text_widget()
            for sequence in ("<<TextChange>>", "<KeyRelease>", "<<Paste>>", "<<Cut>>"):
                text.bind(sequence, lambda e, ed=editor: _on_change(ed), add=True)
            _hooked[editor] = None
        for editor in list(_hooked):
            if editor not in editors:
                _hooked.pop(editor, None)
    except Exception as e:
        print("autosave hook error:", e)
    finally:
        wb.after(HOOK_SCAN_MS, _hook_editors)


# ---------- jaring pengaman (interval) ----------

def _autosave():
    wb = get_workbench()
    try:
        if wb.get_option(OPTION_NAME):
            for editor in wb.get_editor_notebook().get_all_editors():
                _save_editor(editor)
    finally:
        wb.after(INTERVAL_MS, _autosave)


# ---------- recovery saat startup ----------

def _restore_recovery():
    wb = get_workbench()
    recovery_dir = _recovery_dir()
    if not os.path.isdir(recovery_dir):
        return
    opened_dir = _opened_dir()
    os.makedirs(opened_dir, exist_ok=True)
    for index, name in enumerate(sorted(os.listdir(recovery_dir))):
        if not name.endswith(".recovery"):
            continue
        src = os.path.join(recovery_dir, name)
        try:
            dst = os.path.join(
                opened_dir, "recovered_%s_%d.py" % (_SESSION_STAMP, index)
            )
            shutil.move(src, dst)
            wb.get_editor_notebook().show_file(dst)
        except Exception as e:
            print("recovery error:", e)


def load_plugin():
    wb = get_workbench()
    wb.set_default(OPTION_NAME, True)
    wb.set_default(DIR_OPTION, "")
    wb.add_command(
        command_id="toggle_autosave",
        menu_name="tools",
        command_label="Autosave",
        handler=None,
        flag_name=OPTION_NAME,
        group=100,
    )
    wb.add_command(
        command_id="autosave_set_recovery_dir",
        menu_name="tools",
        command_label="Set Recovery Folder...",
        handler=_choose_recovery_dir,
        group=100,
    )
    wb.add_command(
        command_id="autosave_open_recovery_dir",
        menu_name="tools",
        command_label="Open Recovery Folder",
        handler=_open_recovery_dir,
        group=100,
    )
    wb.after(1500, _restore_recovery)
    wb.after(HOOK_SCAN_MS, _hook_editors)
    wb.after(INTERVAL_MS, _autosave)