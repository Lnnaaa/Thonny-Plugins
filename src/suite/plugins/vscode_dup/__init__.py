"""Multi-cursor bergaya VS Code untuk Thonny.

Ctrl+D / Ctrl+K Ctrl+D / Ctrl+Shift+L / Alt+Click / Ctrl+Alt+Up/Down /
Shift+Alt+drag (kolom) / Alt+Shift+I, dengan kursor berkedip per cursor.
"""

from __future__ import annotations

import re
import sys
import tkinter as tk
from contextlib import contextmanager
from tkinter import font as tkfont
from typing import Dict, List, Optional, Tuple

from thonny import get_workbench

TAG_SEL = "vd_sel"
CARET_WIDTH = 2
TICK_MS = 100
BLINK_TICKS = 5
MAX_DRAWN_CARETS = 300
CHORD_MS = 1500
INDENT = "    "

WORD_RE = re.compile(r"[A-Za-z0-9_]+")
NEXT_WORD_RE = re.compile(r"\s*(?:\w+|[^\w\s]+)")
PREV_WORD_RE = re.compile(r"(?:\w+|[^\w\s]+)\s*$")

SHIFT_MASK = 0x1
CTRL_MASK = 0x4
ALT_MASK = 0x20000 if sys.platform == "win32" else 0x8
MODIFIER_KEYS = {
    "Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R",
    "Caps_Lock", "Num_Lock", "Meta_L", "Meta_R", "Super_L", "Super_R",
}
MOVE_KEYS = {"Left", "Right", "Up", "Down", "Home", "End"}

Cursor = Tuple[str, str]  # (nama mark anchor, nama mark head)


class MultiCursor:
    def __init__(self, text: tk.Text) -> None:
        self.text = text
        self.ranges: List[Cursor] = []
        self.primary: Optional[Cursor] = None
        self.query = ""
        self.whole_word = False
        self.column: Optional[Dict[str, Tuple[int, int]]] = None
        self._counter = 0
        self._chord = False
        self._chord_job: Optional[str] = None
        self._line_clip: Optional[str] = None
        self._drag: Optional[Cursor] = None
        self._frames: List[tk.Frame] = []
        self._tick_job: Optional[str] = None
        self._tick_count = 0
        text.tag_configure(TAG_SEL, background="#a8c7fa")
        text.tag_lower(TAG_SEL, "sel")

    # -- util dasar -----------------------------------------------------------

    @staticmethod
    def _pos(index: str) -> Tuple[int, int]:
        line, col = str(index).split(".")
        return int(line), int(col)

    def _span(self, r: Cursor) -> Tuple[str, str]:
        a, h = self.text.index(r[0]), self.text.index(r[1])
        return (a, h) if self._pos(a) <= self._pos(h) else (h, a)

    def _sorted(self) -> List[Cursor]:
        return sorted(self.ranges, key=lambda r: self._pos(self._span(r)[0]))

    def _clamp(self, index: str) -> str:
        idx = self.text.index(index)
        if self.text.compare(idx, ">", "end-1c"):
            return self.text.index("end-1c")
        return idx

    def _new_range(self, anchor: str, head: str, primary: bool = True) -> Cursor:
        self._counter += 1
        r = (f"vd_a{self._counter}", f"vd_h{self._counter}")
        self.text.mark_set(r[0], anchor)
        self.text.mark_set(r[1], head)
        self.ranges.append(r)
        if primary:
            self.primary = r
        return r

    def _drop(self, r: Cursor) -> None:
        self.text.mark_unset(r[0])
        self.text.mark_unset(r[1])
        if r in self.ranges:
            self.ranges.remove(r)
        if self.primary == r:
            self.primary = None

    def clear(self) -> None:
        for r in list(self.ranges):
            self._drop(r)
        self.ranges = []
        self.primary = None
        self.column = None
        self._drag = None
        self.text.tag_remove(TAG_SEL, "1.0", "end")
        self._hide_carets()

    def collapse(self) -> None:
        """Escape: sisakan hanya kursor utama (seleksinya dipertahankan)."""
        if not self.ranges:
            return
        prim = self.primary if self.primary in self.ranges else self.ranges[-1]
        start, end = self._span(prim)
        head = self.text.index(prim[1])
        self.clear()
        self.text.tag_remove("sel", "1.0", "end")
        if start != end:
            self.text.tag_add("sel", start, end)
        self.text.mark_set("insert", head)

    def _normalize(self) -> None:
        """Urutkan kursor dan gabungkan yang tumpang tindih (seperti VS Code)."""
        out: List[Cursor] = []
        for r in self._sorted():
            if out:
                prev = out[-1]
                ps, pe = self._span(prev)
                rs, re_ = self._span(r)
                if self._pos(rs) < self._pos(pe) or rs == ps:
                    new_end = max(pe, re_, key=self._pos)
                    self.text.mark_set(prev[0], ps)
                    self.text.mark_set(prev[1], new_end)
                    if self.primary == r:
                        self.primary = prev
                    if self._drag == r:
                        self._drag = None
                    self.text.mark_unset(r[0])
                    self.text.mark_unset(r[1])
                    continue
            out.append(r)
        self.ranges = out

    def _finish(self, see: bool = True) -> None:
        self._normalize()
        if not self.ranges:
            return
        if self.primary not in self.ranges:
            self.primary = self.ranges[-1]
        text = self.text
        text.tag_remove("sel", "1.0", "end")
        ps, pe = self._span(self.primary)
        if ps != pe:
            text.tag_add("sel", ps, pe)
        text.mark_set("insert", text.index(self.primary[1]))
        if see:
            text.see("insert")
        self._redraw()
        self._start_ticker()

    # -- tampilan: seleksi + kursor tambahan ------------------------------------

    def _redraw(self) -> None:
        text = self.text
        text.tag_remove(TAG_SEL, "1.0", "end")
        bg = text.tag_cget("sel", "background") or text.cget("selectbackground")
        fg = text.tag_cget("sel", "foreground") or text.cget("selectforeground")
        text.tag_configure(TAG_SEL, background=bg, foreground=fg)
        for r in self.ranges:
            if r != self.primary:
                start, end = self._span(r)
                if start != end:
                    text.tag_add(TAG_SEL, start, end)

    def _start_ticker(self) -> None:
        if self._tick_job is None:
            self._tick()

    def _tick(self) -> None:
        self._tick_job = None
        if not self.ranges or not self.text.winfo_exists():
            self._hide_carets()
            return
        self._tick_count += 1
        self._draw_carets((self._tick_count // BLINK_TICKS) % 2 == 0)
        self._tick_job = self.text.after(TICK_MS, self._tick)

    def _hide_carets(self) -> None:
        for frame in self._frames:
            frame.place_forget()

    def _draw_carets(self, visible: bool) -> None:
        """Kursor tambahan = frame tipis di atas Text (Tk hanya punya satu kursor asli)."""
        text = self.text
        heads: List[str] = []
        if visible:
            top = self._pos(text.index("@0,0"))[0]
            bottom = self._pos(text.index(f"@0,{max(text.winfo_height(), 1)}"))[0]
            for r in self.ranges:
                if r == self.primary:
                    continue  # kursor utama sudah digambar Tk
                head = text.index(r[1])
                if top <= self._pos(head)[0] <= bottom:
                    heads.append(head)
                    if len(heads) >= MAX_DRAWN_CARETS:
                        break
        color = text.cget("insertbackground") or "black"
        used = 0
        for head in heads:
            box = text.bbox(head)
            if not box:
                continue
            if used >= len(self._frames):
                self._frames.append(tk.Frame(text, width=CARET_WIDTH, bd=0, highlightthickness=0))
            frame = self._frames[used]
            frame.configure(bg=color)
            frame.place(x=box[0], y=box[1], width=CARET_WIDTH, height=box[3])
            used += 1
        for frame in self._frames[used:]:
            frame.place_forget()

    # -- menambah kursor ------------------------------------------------------

    def _word_at(self, index: str) -> Optional[Tuple[str, str]]:
        line, col = self._pos(index)
        content = self.text.get(f"{line}.0", f"{line}.end")
        for m in WORD_RE.finditer(content):
            if m.start() <= col <= m.end():
                return f"{line}.{m.start()}", f"{line}.{m.end()}"
        return None

    def _ensure_base(self) -> None:
        if self.ranges:
            return
        text = self.text
        insert = text.index("insert")
        if text.tag_ranges("sel"):
            first, last = text.index("sel.first"), text.index("sel.last")
            if insert == first:
                first, last = last, first  # head di awal seleksi
            self._new_range(first, last)
        else:
            self._new_range(insert, insert)

    def _pattern(self) -> Tuple[str, bool]:
        if self.whole_word:
            return rf"\y{re.escape(self.query)}\y", True
        return self.query, False

    def _search(self, start: str) -> str:
        pattern, use_regex = self._pattern()
        found = self.text.search(pattern, start, stopindex="end-1c", regexp=use_regex)
        if not found:  # wrap ke awal dokumen
            found = self.text.search(pattern, "1.0", stopindex="end-1c", regexp=use_regex)
        return found

    def add_next(self, skip: bool = False) -> None:
        """Ctrl+D (skip=True: Ctrl+K Ctrl+D = lewati yang terakhir lalu ambil berikutnya)."""
        text = self.text
        self.column = None
        if not self.ranges:
            if text.tag_ranges("sel"):
                self._ensure_base()
                self.whole_word = False
                self.query = text.get(*self._span(self.primary))
            else:
                word = self._word_at(text.index("insert"))
                if word is None:
                    return
                self._new_range(*word)
                self.whole_word = True
                self.query = text.get(*word)
            self._finish()
            return

        if not self.query:
            # kursor kosong (mis. dari Alt+Click): perluas ke kata dulu, seperti VS Code
            changed = False
            for r in self.ranges:
                start, end = self._span(r)
                if start == end:
                    word = self._word_at(start)
                    if word:
                        text.mark_set(r[0], word[0])
                        text.mark_set(r[1], word[1])
                        changed = True
            if changed:
                self.query = text.get(*self._span(self.primary))
                self.whole_word = True
                self._finish()
            return

        _, primary_end = self._span(self.primary)
        if skip and len(self.ranges) > 1:
            self._drop(self.primary)
        existing = {self._span(r)[0] for r in self.ranges}
        found = self._search(primary_end)
        if found and found not in existing:
            self._new_range(found, f"{found}+{len(self.query)}c")
        self._finish()

    def select_all(self) -> None:
        """Ctrl+Shift+L: pilih semua kemunculan."""
        self.column = None
        if not self.ranges or not self.query:
            self.add_next()
        if not self.ranges or not self.query:
            return
        existing = {self._span(r)[0] for r in self.ranges}
        pattern, use_regex = self._pattern()
        pos = "1.0"
        while True:
            found = self.text.search(pattern, pos, stopindex="end-1c", regexp=use_regex)
            if not found:
                break
            end = self.text.index(f"{found}+{len(self.query)}c")
            if found not in existing:
                self._new_range(found, end, primary=False)
            pos = end
        self._finish()

    def add_caret(self, index: str) -> None:
        """Alt+Click: tambah kursor; klik pada kursor yang ada = hapus kursor itu."""
        text = self.text
        self.column = None
        index = self._clamp(index)
        self._ensure_base()
        self.query = ""
        for r in list(self.ranges):
            start, end = self._span(r)
            if text.compare(start, "<=", index) and text.compare(index, "<=", end):
                if len(self.ranges) > 1:
                    self._drop(r)
                    self._finish()
                return
        self._drag = self._new_range(index, index)
        self._finish(see=False)

    def drag_caret(self, index: str) -> None:
        """Alt+Click lalu tarik: membuat seleksi pada kursor yang baru ditambah."""
        if self._drag is None or self._drag not in self.ranges:
            return
        self.text.mark_set(self._drag[1], self._clamp(index))
        self._finish(see=False)

    def add_caret_vertical(self, direction: int) -> None:
        """Ctrl+Alt+Up/Down."""
        text = self.text
        self.column = None
        self._ensure_base()
        self.query = ""
        heads = [text.index(r[1]) for r in self.ranges]
        ref = min(heads, key=self._pos) if direction < 0 else max(heads, key=self._pos)
        new = text.index(f"{ref}{'+' if direction > 0 else '-'}1line")
        if self._pos(new)[0] == self._pos(ref)[0]:
            return  # sudah di baris pertama/terakhir
        self._new_range(new, new)
        self._finish()

    def cursors_to_line_ends(self) -> None:
        """Alt+Shift+I: satu kursor di ujung setiap baris yang tersentuh seleksi."""
        self.column = None
        self._ensure_base()
        self.query = ""
        lines = set()
        for r in self.ranges:
            start, end = self._span(r)
            first, last = self._pos(start)[0], self._pos(end)[0]
            if self._pos(end)[1] == 0 and last > first:
                last -= 1
            lines.update(range(first, last + 1))
        for r in list(self.ranges):
            self._drop(r)
        for line in sorted(lines):
            self._new_range(f"{line}.end", f"{line}.end")
        self._finish()

    # -- seleksi kolom (Shift+Alt+drag / Ctrl+Shift+Alt+panah) --------------------

    def _visual_pos(self, x: int, y: int) -> Tuple[int, int]:
        text = self.text
        line, col = self._pos(text.index(f"@{x},{y}"))
        box = text.bbox(f"{line}.0")
        if box:
            width = max(1, tkfont.Font(font=text.cget("font")).measure("0"))
            col = max(0, round((x - box[0]) / width))
        return line, col

    def column_begin(self, x: int, y: int) -> None:
        self.clear()
        pos = self._visual_pos(x, y)
        self.column = {"anchor": pos, "head": pos}
        self._apply_column()

    def column_drag(self, x: int, y: int) -> None:
        if self.column:
            self.column["head"] = self._visual_pos(x, y)
            self._apply_column()

    def column_move(self, d_line: int, d_col: int) -> None:
        if not self.column:
            line, col = self._pos(self.text.index("insert"))
            self.clear()
            self.column = {"anchor": (line, col), "head": (line, col)}
        last = self._pos(self.text.index("end-1c"))[0]
        h_line, h_col = self.column["head"]
        self.column["head"] = (max(1, min(last, h_line + d_line)), max(0, h_col + d_col))
        self._apply_column()

    def _apply_column(self) -> None:
        text = self.text
        a_line, a_col = self.column["anchor"]
        h_line, h_col = self.column["head"]
        for r in list(self.ranges):
            self._drop(r)
        for line in range(min(a_line, h_line), max(a_line, h_line) + 1):
            length = len(text.get(f"{line}.0", f"{line}.end"))
            r = self._new_range(
                f"{line}.{min(a_col, length)}", f"{line}.{min(h_col, length)}", primary=False
            )
            if line == h_line:
                self.primary = r
        self.query = ""
        self._finish()

    # -- pergerakan -----------------------------------------------------------

    def _word_right(self, index: str) -> str:
        line, col = self._pos(index)
        content = self.text.get(f"{line}.0", f"{line}.end")
        if col >= len(content):
            last = self._pos(self.text.index("end-1c"))[0]
            return f"{line + 1}.0" if line < last else index
        m = NEXT_WORD_RE.match(content, col)
        return f"{line}.{m.end() if m else len(content)}"

    def _word_left(self, index: str) -> str:
        line, col = self._pos(index)
        if col == 0:
            return self.text.index(f"{line - 1}.end") if line > 1 else index
        before = self.text.get(f"{line}.0", index)
        m = PREV_WORD_RE.search(before)
        return f"{line}.{m.start() if m else 0}"

    def _smart_home(self, index: str) -> str:
        line, col = self._pos(index)
        content = self.text.get(f"{line}.0", f"{line}.end")
        first = len(content) - len(content.lstrip(" \t"))
        return f"{line}.{0 if col == first else first}"

    def move(self, key: str, extend: bool = False, word: bool = False) -> None:
        text = self.text
        for r in self.ranges:
            start, end = self._span(r)
            head = text.index(r[1])
            selected = start != end
            if key == "Left":
                if word:
                    new = self._word_left(head)
                elif selected and not extend:
                    new = start
                else:
                    new = text.index(f"{head}-1c")
            elif key == "Right":
                if word:
                    new = self._word_right(head)
                elif selected and not extend:
                    new = end
                else:
                    new = text.index(f"{head}+1c")
            elif key == "Up":
                new = text.index(f"{head}-1line")
            elif key == "Down":
                new = text.index(f"{head}+1line")
            elif key == "Home":
                new = self._smart_home(head)
            else:  # End
                new = text.index(f"{head} lineend")
            new = self._clamp(new)
            text.mark_set(r[1], new)
            if not extend:
                text.mark_set(r[0], new)
        self._finish()

    # -- edit di semua kursor ---------------------------------------------------

    @contextmanager
    def _undo_group(self):
        """Satu langkah Undo untuk seluruh edit (autoseparators Tk memecah delete/insert)."""
        text = self.text
        auto = text.cget("autoseparators")
        text.edit_separator()
        text.configure(autoseparators=False)
        try:
            yield
        finally:
            text.configure(autoseparators=auto)
            text.edit_separator()

    def _edit(self, fn) -> None:
        text = self.text
        items = self._sorted()
        with self._undo_group():
            for r in reversed(items):  # dari belakang agar indeks kursor di depan tidak bergeser
                start, end = self._span(r)
                new = fn(start, end, r)
                text.mark_set(r[0], new)
                text.mark_set(r[1], new)
        self._finish()

    def type_text(self, value: str) -> None:
        def fn(start, end, _r):
            if start != end:
                self.text.delete(start, end)
            self.text.insert(start, value)
            return self.text.index(f"{start}+{len(value)}c")

        self._edit(fn)

    def newline(self) -> None:
        def fn(start, end, _r):
            text = self.text
            if start != end:
                text.delete(start, end)
            line, col = self._pos(start)
            before = text.get(f"{line}.0", start)
            indent = before[: len(before) - len(before.lstrip(" \t"))]
            if before.rstrip().endswith(":"):
                indent += INDENT
            insert = "\n" + indent
            text.insert(start, insert)
            return text.index(f"{start}+{len(insert)}c")

        self._edit(fn)

    def backspace(self) -> None:
        def fn(start, end, _r):
            text = self.text
            if start != end:
                text.delete(start, end)
                return start
            line, col = self._pos(start)
            if col == 0:
                if line == 1:
                    return start
                prev = text.index(f"{start}-1c")
                text.delete(prev, start)
                return prev
            before = text.get(f"{line}.0", start)
            if set(before) == {" "}:  # mundur satu tab stop saat di indentasi
                target = f"{line}.{col - (((col - 1) % len(INDENT)) + 1)}"
                text.delete(target, start)
                return target
            prev = text.index(f"{start}-1c")
            text.delete(prev, start)
            return prev

        self._edit(fn)

    def delete_forward(self) -> None:
        def fn(start, end, _r):
            if start != end:
                self.text.delete(start, end)
            elif self.text.compare(start, "<", "end-1c"):
                self.text.delete(start, f"{start}+1c")
            return start

        self._edit(fn)

    def delete_word(self, left: bool) -> None:
        def fn(start, end, _r):
            if start != end:
                self.text.delete(start, end)
                return start
            target = self._word_left(start) if left else self._word_right(start)
            a, b = (target, start) if left else (start, target)
            if a != b:
                self.text.delete(a, b)
            return a

        self._edit(fn)

    # -- clipboard ------------------------------------------------------------

    def copy_text(self, cut: bool = False) -> None:
        text = self.text
        spans = [self._span(r) for r in self._sorted()]
        filled = [(s, e) for s, e in spans if s != e]
        if filled:
            payload = "\n".join(text.get(s, e) for s, e in filled)
            self._line_clip = None
        else:  # semua kursor kosong: salin baris masing-masing
            lines = sorted({self._pos(s)[0] for s, _ in spans})
            payload = "\n".join(text.get(f"{n}.0", f"{n}.end") for n in lines) + "\n"
            self._line_clip = payload
        text.clipboard_clear()
        text.clipboard_append(payload)
        if not cut:
            return
        if filled:
            def fn(start, end, _r):
                if start != end:
                    text.delete(start, end)
                return start

            self._edit(fn)
            return
        with self._undo_group():
            for n in reversed(lines):
                total = self._pos(text.index("end-1c"))[0]
                if n < total:
                    text.delete(f"{n}.0", f"{n + 1}.0")
                elif n > 1:
                    text.delete(f"{n - 1}.end", f"{n}.end")
                else:
                    text.delete("1.0", "end-1c")
        target = min(min(lines), self._pos(text.index("end-1c"))[0])
        self.clear()
        text.tag_remove("sel", "1.0", "end")
        text.mark_set("insert", f"{target}.0")

    def paste(self) -> None:
        text = self.text
        try:
            clip = text.clipboard_get()
        except tk.TclError:
            return
        items = self._sorted()
        is_line = clip == self._line_clip
        body = clip[:-1] if is_line else clip
        parts = body.split("\n")
        if len(parts) == len(items):  # satu baris per kursor
            pieces = dict(zip(items, parts))
        else:
            pieces = {r: body for r in items}

        def fn(start, end, r):
            if start != end:
                text.delete(start, end)
            piece = pieces[r]
            if is_line:
                line, col = self._pos(start)
                piece += "\n"
                text.insert(f"{line}.0", piece)
                return f"{line + piece.count(chr(10))}.{col}"
            text.insert(start, piece)
            return text.index(f"{start}+{len(piece)}c")

        self._edit(fn)

    # -- chord Ctrl+K Ctrl+D ----------------------------------------------------

    def start_chord(self) -> None:
        self._chord = True
        if self._chord_job is not None:
            self.text.after_cancel(self._chord_job)
        self._chord_job = self.text.after(CHORD_MS, self._end_chord)

    def _end_chord(self) -> None:
        self._chord = False
        self._chord_job = None

    def take_chord(self) -> bool:
        active = self._chord
        if active:
            if self._chord_job is not None:
                self.text.after_cancel(self._chord_job)
            self._end_chord()
        return active

    # -- keyboard ---------------------------------------------------------------

    def on_key(self, event) -> Optional[str]:
        key = event.keysym
        if not self.ranges or key in MODIFIER_KEYS:
            return None
        if key == "Escape":
            self.collapse()
            return None
        if len(self.ranges) < 2:
            self.clear()  # kursor tunggal: biarkan perilaku bawaan Tk/Thonny
            return None

        self.column = None
        shift = bool(event.state & SHIFT_MASK)
        ctrl = bool(event.state & CTRL_MASK)
        alt = bool(event.state & ALT_MASK)

        if alt:
            self.clear()
            return None
        if ctrl:
            if key in ("Left", "Right"):
                self.move(key, extend=shift, word=True)
                return "break"
            if key == "BackSpace":
                self.delete_word(True)
                return "break"
            if key == "Delete":
                self.delete_word(False)
                return "break"
            if not shift and key.lower() == "c":
                self.copy_text()
                return "break"
            if not shift and key.lower() == "x":
                self.copy_text(cut=True)
                return "break"
            if not shift and key.lower() == "v":
                self.paste()
                return "break"
            self.clear()
            return None

        if key in MOVE_KEYS:
            self.move(key, extend=shift)
            return "break"
        if key == "BackSpace":
            self.backspace()
            return "break"
        if key == "Delete":
            self.delete_forward()
            return "break"
        if key in ("Return", "KP_Enter"):
            self.newline()
            return "break"
        if key == "Tab":
            self.type_text(INDENT)
            return "break"
        if len(event.char) == 1 and ord(event.char) >= 32 and ord(event.char) != 127:
            self.type_text(event.char)
            return "break"

        self.clear()  # Page Up/Down, Shift+Tab, dll
        return None

    def on_click(self, _event) -> None:
        if self.ranges:
            self.clear()


_instances: Dict[tk.Text, MultiCursor] = {}


def _get(text: tk.Text) -> MultiCursor:
    for stale in [t for t in _instances if not t.winfo_exists()]:
        del _instances[stale]
    inst = _instances.get(text)
    if inst is None:
        inst = _instances[text] = MultiCursor(text)
    return inst


def _on_editor_text_created(event) -> None:
    text = event.text_widget
    tag = "VsDup" + str(text)
    if tag in text.bindtags():
        return
    # tag didahulukan agar "break" menghalangi Ctrl+D bawaan Thonny (Send EOF)
    text.bindtags((tag,) + text.bindtags())

    def to_front() -> None:
        # Plugin lain (mis. AutoClose) juga menaruh tag di depan. Dijalankan setelah
        # semua handler EditorTextCreated selesai agar tag ini tetap paling depan.
        if text.winfo_exists():
            others = tuple(t for t in text.bindtags() if t != tag)
            text.bindtags((tag,) + others)

    text.after_idle(to_front)

    def bind(sequences, handler) -> None:
        def wrapper(e) -> str:
            handler(e)
            return "break"

        for sequence in sequences:
            text.bind_class(tag, sequence, wrapper)

    def ctrl_d(_e) -> None:
        mc = _get(text)
        mc.add_next(skip=mc.take_chord())

    bind(("<Control-d>", "<Control-D>"), ctrl_d)
    bind(("<Control-k>",), lambda e: _get(text).start_chord())
    bind(("<Control-Shift-L>", "<Control-Shift-l>"), lambda e: _get(text).select_all())
    bind(("<Alt-Shift-I>", "<Alt-Shift-i>"), lambda e: _get(text).cursors_to_line_ends())
    bind(("<Control-Alt-Up>",), lambda e: _get(text).add_caret_vertical(-1))
    bind(("<Control-Alt-Down>",), lambda e: _get(text).add_caret_vertical(1))
    bind(("<Alt-Button-1>",), lambda e: _get(text).add_caret(f"@{e.x},{e.y}"))
    bind(("<Alt-B1-Motion>",), lambda e: _get(text).drag_caret(f"@{e.x},{e.y}"))
    bind(("<Shift-Alt-Button-1>",), lambda e: _get(text).column_begin(e.x, e.y))
    bind(("<Shift-Alt-B1-Motion>",), lambda e: _get(text).column_drag(e.x, e.y))
    bind(("<Control-Shift-Alt-Up>",), lambda e: _get(text).column_move(-1, 0))
    bind(("<Control-Shift-Alt-Down>",), lambda e: _get(text).column_move(1, 0))
    bind(("<Control-Shift-Alt-Left>",), lambda e: _get(text).column_move(0, -1))
    bind(("<Control-Shift-Alt-Right>",), lambda e: _get(text).column_move(0, 1))

    # handler yang meneruskan event ke binding lain (tanpa "break") bila mengembalikan None
    text.bind_class(tag, "<Key>", lambda e: _get(text).on_key(e))
    text.bind_class(tag, "<Button-1>", lambda e: _get(text).on_click(e))


def _menu_add_next() -> None:
    editor = get_workbench().get_editor_notebook().get_current_editor()
    if editor is not None:
        _get(editor.get_text_widget()).add_next()


def load_plugin() -> None:
    wb = get_workbench()
    # tanpa default_sequence: shortcut di-bind langsung ke widget teks editor
    wb.add_command(
        "vscode_select_next",
        "edit",
        "Add next occurrence (Ctrl+D di editor)",
        _menu_add_next,
    )
    wb.bind("EditorTextCreated", _on_editor_text_created, True)