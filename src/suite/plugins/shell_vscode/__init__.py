# -*- coding: utf-8 -*-
import os
import queue
import re
import shutil
import sys
import threading
import tkinter as tk
import tkinter.font as tkfont
from logging import getLogger
from tkinter import ttk

from thonny import get_runner, get_workbench
from thonny.common import get_augmented_system_path, get_exe_dirs
from thonny.running import get_environment_overrides_for_python_subprocess

logger = getLogger(__name__)

try:
    import pyte
    from winpty import PtyProcess

    _IMPORT_ERROR = None
except Exception as _exc:
    pyte = None
    PtyProcess = None
    _IMPORT_ERROR = _exc

BG = "#1e1e1e"
FG = "#cccccc"
SELECTION = "#264f78"
CURSOR = "#aeafad"
MAX_SCROLLBACK = 5000
POLL_MS = 33
MAX_CHUNKS_PER_POLL = 200

NAMED_COLORS = {
    "black": "#000000", "red": "#cd3131", "green": "#0dbc79", "brown": "#e5e510",
    "blue": "#2472c8", "magenta": "#bc3fbc", "cyan": "#11a8cd", "white": "#e5e5e5",
    "brightblack": "#666666", "brightred": "#f14c4c", "brightgreen": "#23d18b",
    "brightbrown": "#f5f543", "brightblue": "#3b8eea", "brightmagenta": "#d670d6",
    "brightcyan": "#29b8db", "brightwhite": "#ffffff",
}

KEYMAP = {
    "Return": "\r", "KP_Enter": "\r", "BackSpace": "\x7f", "Tab": "\t", "Escape": "\x1b",
    "Up": "\x1b[A", "Down": "\x1b[B", "Right": "\x1b[C", "Left": "\x1b[D",
    "Home": "\x1b[H", "End": "\x1b[F", "Delete": "\x1b[3~", "Insert": "\x1b[2~",
    "Prior": "\x1b[5~", "Next": "\x1b[6~",
}

MODIFIER_KEYS = {
    "Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R",
    "Caps_Lock", "Num_Lock", "Win_L", "Win_R", "Meta_L", "Meta_R",
}


def row_runs(row, columns, strip=False):
    """Ubah satu baris pyte menjadi list (teks, (fg, bg, reverse))."""
    runs = []
    buf = []
    key = None
    for x in range(columns):
        ch = row[x]
        k = (ch.fg, ch.bg, bool(ch.reverse))
        if k != key:
            if buf:
                runs.append(("".join(buf), key))
            buf = []
            key = k
        buf.append(ch.data)
    if buf:
        runs.append(("".join(buf), key))
    if strip:
        while runs and not runs[-1][0].strip():
            runs.pop()
        if runs:
            runs[-1] = (runs[-1][0].rstrip(), runs[-1][1])
    return runs


_ScreenBase = pyte.Screen if pyte is not None else object


class ScrollbackScreen(_ScreenBase):
    """pyte.Screen yang menyimpan baris yang keluar dari atas layar (scrollback)
    dan meneruskan balasan query terminal (mis. posisi kursor) ke proses."""

    def __init__(self, columns, lines, send):
        super().__init__(columns, lines)
        self._send = send
        self.scrolled = []

    def index(self):
        if self.margins is None and self.cursor.y == self.lines - 1:
            self.scrolled.append(row_runs(self.buffer[0], self.columns, strip=True))
        super().index()

    def write_process_input(self, data):
        self._send(data)


def _find_git_bash():
    candidates = []
    git = shutil.which("git.exe") or shutil.which("git")
    if git:
        root = os.path.dirname(os.path.dirname(git))
        candidates.append(os.path.join(root, "bin", "bash.exe"))
    for env_name in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        base = os.environ.get(env_name)
        if base:
            candidates.append(os.path.join(base, "Git", "bin", "bash.exe"))
            candidates.append(os.path.join(base, "Programs", "Git", "bin", "bash.exe"))
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def detect_shells():
    shells = {}
    pwsh = shutil.which("pwsh.exe")
    if pwsh:
        shells["PowerShell 7"] = [pwsh]
    powershell = shutil.which("powershell.exe")
    if powershell:
        shells["PowerShell"] = [powershell]
    comspec = os.environ.get("COMSPEC", r"C:\Windows\System32\cmd.exe")
    if os.path.isfile(comspec):
        shells["Command Prompt"] = [comspec]
    git_bash = _find_git_bash()
    if git_bash:
        shells["Git Bash"] = [git_bash, "--login", "-i"]
    wsl = shutil.which("wsl.exe")
    if wsl:
        shells["WSL"] = [wsl]
    return shells


def _build_env():
    """Env yang sama dengan Tools > Open system shell, supaya python/pip
    di terminal = interpreter yang dipakai Thonny."""
    env = dict(os.environ)
    try:
        proxy = get_runner().get_backend_proxy()
        if proxy and proxy.has_local_interpreter():
            target_executable = proxy.get_target_executable()
        else:
            target_executable = sys.executable

        exe_dirs = get_exe_dirs()
        if proxy is not None and hasattr(proxy, "get_exe_dirs") and proxy.get_exe_dirs():
            exe_dirs = proxy.get_exe_dirs() + exe_dirs

        overrides = get_environment_overrides_for_python_subprocess(target_executable)
        overrides["PATH"] = get_augmented_system_path(exe_dirs)

        exe_dir = os.path.dirname(target_executable)
        if os.path.isfile(os.path.join(exe_dir, "activate.bat")):
            # virtualenv: cukup PATH + VIRTUAL_ENV
            overrides["PATH"] = exe_dir + os.pathsep + env.get("PATH", "")
            overrides["VIRTUAL_ENV"] = os.path.dirname(exe_dir)

        for key, value in overrides.items():
            if value is None:
                env.pop(key, None)
            else:
                env[key] = str(value)
    except Exception:
        logger.exception("Could not build terminal environment")
    return env


class TerminalView(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        self.proc = None
        self.screen = None
        self.stream = None
        self._generation = 0
        self._queue = queue.Queue()
        self._tags = set()
        self._poll_job = None
        self._resize_job = None

        if _IMPORT_ERROR is not None:
            ttk.Label(
                self,
                justify="left",
                text="Terminal membutuhkan paket pywinpty dan pyte.\n"
                "Jalankan: python -m pip install pywinpty pyte\n"
                "(ke interpreter yang menjalankan Thonny), lalu restart Thonny.\n\n"
                "Error: %r" % (_IMPORT_ERROR,),
            ).grid(row=0, column=0, padx=10, pady=10, sticky="nw")
            return

        self.shells = detect_shells()
        if not self.shells:
            ttk.Label(self, text="Tidak ada shell yang terdeteksi.").grid(
                row=0, column=0, padx=10, pady=10, sticky="nw"
            )
            return

        toolbar = ttk.Frame(self)
        toolbar.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.shell_var = tk.StringVar(value=next(iter(self.shells)))
        combo = ttk.Combobox(
            toolbar, textvariable=self.shell_var, values=list(self.shells), state="readonly", width=18
        )
        combo.pack(side="left", padx=4, pady=2)
        combo.bind("<<ComboboxSelected>>", lambda e: self._start())
        ttk.Button(toolbar, text="Restart", command=self._start).pack(side="left", padx=2)
        ttk.Button(toolbar, text="Clear", command=self._clear).pack(side="left", padx=2)

        self.text = tk.Text(
            self, wrap="none", font="EditorFont", background=BG, foreground=FG,
            insertwidth=0, borderwidth=0, highlightthickness=0, padx=0, pady=0,
            selectbackground=SELECTION, inactiveselectbackground=SELECTION, undo=False,
        )
        self.text.grid(row=1, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(self, orient="vertical", command=self.text.yview)
        scroll.grid(row=1, column=1, sticky="ns")
        self.text.configure(yscrollcommand=scroll.set)

        self.text.tag_configure("cursor", background=CURSOR, foreground=BG)
        self.text.mark_set("live", "1.0")
        self.text.mark_gravity("live", "left")

        self.text.bind("<Key>", self._on_key)
        self.text.bind("<Button-1>", lambda e: self.text.focus_set(), True)
        self.text.bind("<Button-2>", lambda e: "break")
        self.text.bind("<Button-3>", self._on_right_click)
        self.text.bind("<Configure>", self._on_configure)
        self.bind("<Destroy>", self._on_destroy)

        self.after(100, self._start)
        self._poll()

    # ---------- sesi ----------
    def _start_dir(self):
        try:
            editor = get_workbench().get_editor_notebook().get_current_editor()
            filename = editor.get_filename() if editor else None
            if filename and os.path.isdir(os.path.dirname(filename)):
                return os.path.dirname(filename)
        except Exception:
            pass
        return os.path.expanduser("~")

    def _measure(self):
        font = tkfont.nametofont("EditorFont")
        cw = max(font.measure("0"), 1)
        lh = max(font.metrics("linespace"), 1)
        w = self.text.winfo_width()
        h = self.text.winfo_height()
        cols = w // cw if w > 50 else 120
        rows = h // lh if h > 50 else 30
        return max(cols, 20), max(rows, 5)

    def _kill(self):
        proc, self.proc = self.proc, None
        if proc is not None:
            try:
                proc.terminate(force=True)
            except Exception:
                logger.exception("Could not terminate terminal process")

    def _start(self):
        self._kill()
        self._generation += 1
        generation = self._generation

        self.text.delete("1.0", "end")
        self.text.mark_set("live", "1.0")
        cols, rows = self._measure()
        self.screen = ScrollbackScreen(cols, rows, self._send)
        self.stream = pyte.Stream(self.screen)

        name = self.shell_var.get()
        try:
            self.proc = PtyProcess.spawn(
                self.shells[name], cwd=self._start_dir(), env=_build_env(), dimensions=(rows, cols)
            )
        except Exception as exc:
            logger.exception("Could not start %s", name)
            self.proc = None
            self.stream.feed("Gagal menjalankan %s: %s\r\n" % (name, exc))
            self._render()
            return

        threading.Thread(target=self._reader, args=(self.proc, generation), daemon=True).start()
        self.text.focus_set()

    def _reader(self, proc, generation):
        while True:
            try:
                data = proc.read(4096)
            except EOFError:
                break
            except Exception:
                break
            if data:
                self._queue.put((generation, data))
        self._queue.put((generation, None))

    def _send(self, data):
        proc = self.proc
        if proc is None:
            return
        try:
            proc.write(data)
        except Exception:
            logger.exception("Could not write to terminal process")

    # ---------- output ----------
    def _poll(self):
        dirty = False
        try:
            for _ in range(MAX_CHUNKS_PER_POLL):
                generation, data = self._queue.get_nowait()
                if generation != self._generation or self.stream is None:
                    continue
                try:
                    if data is None:
                        self.stream.feed("\r\n[Proses selesai - klik Restart]\r\n")
                    else:
                        self.stream.feed(data)
                except Exception:
                    logger.exception("Could not parse terminal output")
                dirty = True
        except queue.Empty:
            pass
        if dirty:
            self._render()
        self._poll_job = self.after(POLL_MS, self._poll)

    @staticmethod
    def _color(name, default):
        if name == "default":
            return default
        if name in NAMED_COLORS:
            return NAMED_COLORS[name]
        if re.fullmatch(r"[0-9a-fA-F]{6}", name):
            return "#" + name
        return default

    def _tags_for(self, key):
        fg, bg, reverse = key
        if fg == "default" and bg == "default" and not reverse:
            return ()
        name = "c|%s|%s|%d" % (fg, bg, reverse)
        if name not in self._tags:
            f = self._color(fg, FG)
            b = self._color(bg, BG)
            if reverse:
                f, b = b, f
            self.text.tag_configure(name, foreground=f, background=b)
            self.text.tag_raise("sel")
            self._tags.add(name)
        return (name,)

    def _insert_runs(self, runs):
        for chunk, key in runs:
            self.text.insert("end-1c", chunk, self._tags_for(key))

    def _render(self):
        if self.screen is None:
            return
        text = self.text
        at_bottom = text.yview()[1] >= 0.999

        text.delete("live", "end")
        for runs in self.screen.scrolled:
            self._insert_runs(runs)
            text.insert("end-1c", "\n")
        self.screen.scrolled.clear()

        text.mark_set("live", "end-1c")
        lines = self.screen.lines
        for y in range(lines):
            self._insert_runs(row_runs(self.screen.buffer[y], self.screen.columns))
            if y < lines - 1:
                text.insert("end-1c", "\n")

        live_line = int(text.index("live").split(".")[0])
        if live_line > MAX_SCROLLBACK + 1:
            text.delete("1.0", "%d.0" % (live_line - MAX_SCROLLBACK))
            live_line = int(text.index("live").split(".")[0])

        text.tag_remove("cursor", "1.0", "end")
        if not self.screen.cursor.hidden:
            cx = min(self.screen.cursor.x, self.screen.columns - 1)
            idx = "%d.%d" % (live_line + self.screen.cursor.y, cx)
            text.tag_add("cursor", idx, idx + "+1c")
            text.tag_raise("sel")
            text.tag_raise("cursor")

        if at_bottom:
            text.see("end")

    def _clear(self):
        self.text.delete("1.0", "live")

    # ---------- input ----------
    def _copy(self):
        try:
            selected = self.text.get("sel.first", "sel.last")
        except tk.TclError:
            return
        self.clipboard_clear()
        self.clipboard_append(selected)
        self.text.tag_remove("sel", "1.0", "end")

    def _paste(self):
        try:
            data = self.clipboard_get()
        except tk.TclError:
            return
        self._send(data.replace("\r\n", "\n").replace("\n", "\r"))

    def _on_right_click(self, event):
        if self.text.tag_ranges("sel"):
            self._copy()
        else:
            self._paste()
        return "break"

    def _on_key(self, event):
        keysym = event.keysym
        ctrl = bool(event.state & 0x4)
        shift = bool(event.state & 0x1)

        if keysym in MODIFIER_KEYS:
            return "break"
        if len(keysym) > 1 and keysym[0] == "F" and keysym[1:].isdigit():
            return None  # biarkan F5 dll. diproses Thonny

        if ctrl and keysym.lower() == "c":
            if shift or self.text.tag_ranges("sel"):
                self._copy()
            else:
                self._send("\x03")
            return "break"
        if ctrl and keysym.lower() == "v":
            self._paste()
            return "break"

        if ctrl and keysym in ("Left", "Right"):
            seq = "\x1b[1;5D" if keysym == "Left" else "\x1b[1;5C"
        elif keysym in ("ISO_Left_Tab",) or (shift and keysym == "Tab"):
            seq = "\x1b[Z"
        elif ctrl and keysym == "BackSpace":
            seq = "\x17"
        elif keysym in KEYMAP:
            seq = KEYMAP[keysym]
        elif event.char:
            seq = event.char
        else:
            return "break"

        self._send(seq)
        return "break"

    # ---------- ukuran & penutupan ----------
    def _on_configure(self, event):
        if self._resize_job is not None:
            self.after_cancel(self._resize_job)
        self._resize_job = self.after(150, self._apply_size)

    def _apply_size(self):
        self._resize_job = None
        if self.screen is None:
            return
        cols, rows = self._measure()
        if (cols, rows) == (self.screen.columns, self.screen.lines):
            return
        self.screen.resize(rows, cols)
        if self.proc is not None:
            try:
                self.proc.setwinsize(rows, cols)
            except Exception:
                logger.exception("Could not resize terminal")
        self._render()

    def _on_destroy(self, event):
        if event.widget is not self:
            return
        for job in (self._poll_job, self._resize_job):
            if job is not None:
                try:
                    self.after_cancel(job)
                except Exception:
                    pass
        self._kill()


def load_plugin():
    get_workbench().add_view(TerminalView, "Terminal", "s")