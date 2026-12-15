"""Find & Replace bergaya VS Code untuk Thonny."""

from __future__ import annotations

import re
import tkinter as tk
from tkinter import ttk
from typing import Dict, List, Optional, Tuple

from thonny import get_workbench
from thonny.ui_utils import select_sequence

MAX_MATCHES = 5000
REFRESH_MS = 300
TAG_MATCH = "vf_match"
TAG_CURRENT = "vf_current"

Match = Tuple[str, str]


class FindBar(ttk.Frame):
    def __init__(self, text: tk.Text) -> None:
        super().__init__(text.master, padding=(6, 4), relief="solid", borderwidth=1)
        self.text = text
        self.matches: List[Match] = []
        self.current = -1
        self._job: Optional[str] = None
        self._replace_visible = False

        self.find_var = tk.StringVar(master=self)
        self.replace_var = tk.StringVar(master=self)
        self.case_var = tk.BooleanVar(master=self, value=False)
        self.word_var = tk.BooleanVar(master=self, value=False)
        self.regex_var = tk.BooleanVar(master=self, value=False)
        self.info_var = tk.StringVar(master=self, value="")

        # Baris 0: find
        self.expand_btn = ttk.Button(self, text="›", width=2, command=self.toggle_replace)
        self.expand_btn.grid(row=0, column=0, padx=(0, 4))
        self.find_entry = ttk.Entry(self, textvariable=self.find_var, width=28)
        self.find_entry.grid(row=0, column=1, sticky="ew")
        ttk.Label(self, textvariable=self.info_var, width=16, anchor="center").grid(
            row=0, column=2, padx=4
        )
        for col, (label, var) in enumerate(
            (("Aa", self.case_var), ("ab", self.word_var), (".*", self.regex_var)), start=3
        ):
            ttk.Checkbutton(
                self, text=label, variable=var, style="Toolbutton", width=3, command=self.refresh
            ).grid(row=0, column=col, padx=1)
        ttk.Button(self, text="↑", width=2, command=self.prev_match).grid(row=0, column=6, padx=1)
        ttk.Button(self, text="↓", width=2, command=self.next_match).grid(row=0, column=7, padx=1)
        ttk.Button(self, text="✕", width=2, command=self.hide).grid(row=0, column=8, padx=(1, 0))

        # Baris 1: replace (tersembunyi default)
        self.replace_entry = ttk.Entry(self, textvariable=self.replace_var, width=28)
        self.replace_frame = ttk.Frame(self)
        ttk.Button(self.replace_frame, text="Replace", command=self.replace_one).pack(side="left")
        ttk.Button(self.replace_frame, text="Replace all", command=self.replace_all).pack(
            side="left", padx=4
        )

        self.columnconfigure(1, weight=1)

        self.find_entry.bind("<Return>", lambda e: self.next_match() or "break")
        self.find_entry.bind("<Shift-Return>", lambda e: self.prev_match() or "break")
        self.find_entry.bind("<Escape>", lambda e: self.hide() or "break")
        self.replace_entry.bind("<Return>", lambda e: self.replace_one() or "break")
        self.replace_entry.bind("<Escape>", lambda e: self.hide() or "break")
        self.find_var.trace_add("write", lambda *a: self.refresh())

        text.bind("<<TextChange>>", self._on_text_change, True)
        self._configure_tags()

    # -- tampilan -------------------------------------------------------------

    def _configure_tags(self) -> None:
        self.text.tag_configure(TAG_MATCH, background="#ffe58a", foreground="#000000")
        self.text.tag_configure(TAG_CURRENT, background="#ff9f43", foreground="#000000")
        self.text.tag_lower(TAG_MATCH, "sel")  # seleksi tetap terlihat di atas highlight
        self.text.tag_lower(TAG_CURRENT, "sel")

    def show(self, with_replace: bool = False) -> None:
        seed = self._selected_text()
        if seed:
            self.find_var.set(seed)
        self.place(relx=1.0, x=-24, y=4, anchor="ne")
        self.lift()
        if with_replace and not self._replace_visible:
            self.toggle_replace()
        (self.replace_entry if with_replace else self.find_entry).focus_set()
        self.find_entry.selection_range(0, tk.END)
        self.refresh()

    def hide(self) -> None:
        self._cancel_job()
        self.place_forget()
        self._clear_tags()
        self.matches, self.current = [], -1
        self.text.focus_set()

    def toggle_replace(self) -> None:
        self._replace_visible = not self._replace_visible
        if self._replace_visible:
            self.replace_entry.grid(row=1, column=1, sticky="ew", pady=(4, 0))
            self.replace_frame.grid(row=1, column=2, columnspan=7, sticky="w", pady=(4, 0), padx=4)
        else:
            self.replace_entry.grid_remove()
            self.replace_frame.grid_remove()
        self.expand_btn.configure(text="⌄" if self._replace_visible else "›")

    def _selected_text(self) -> str:
        try:
            if self.text.tag_ranges("sel"):
                selected = self.text.get("sel.first", "sel.last")
                if selected and "\n" not in selected:
                    return selected
        except tk.TclError:
            pass
        return ""

    def _clear_tags(self) -> None:
        self.text.tag_remove(TAG_MATCH, "1.0", "end")
        self.text.tag_remove(TAG_CURRENT, "1.0", "end")

    # -- pencarian ------------------------------------------------------------

    def _pattern(self, query: str) -> Tuple[str, bool]:
        if self.regex_var.get():
            return (rf"\y(?:{query})\y" if self.word_var.get() else query), True
        if self.word_var.get():
            return rf"\y{re.escape(query)}\y", True
        return query, False

    def _find_all(self) -> List[Match]:
        query = self.find_var.get()
        if not query:
            return []
        pattern, use_regex = self._pattern(query)
        count = tk.IntVar(master=self)
        nocase = not self.case_var.get()
        matches: List[Match] = []
        pos = "1.0"
        while len(matches) < MAX_MATCHES:
            start = self.text.search(
                pattern, pos, stopindex="end-1c", regexp=use_regex, nocase=nocase, count=count
            )
            if not start:
                break
            length = count.get()
            end = self.text.index(f"{start}+{length}c")
            matches.append((start, end))
            pos = end if length > 0 else self.text.index(f"{start}+1c")
        return matches

    def refresh(self, move: bool = True) -> None:
        self._cancel_job()
        prev_start = self.matches[self.current][0] if 0 <= self.current < len(self.matches) else None
        self._clear_tags()
        self.matches, self.current = [], -1
        try:
            matches = self._find_all()
        except tk.TclError:
            self.info_var.set("Regex tidak valid")
            return
        self.matches = matches
        if not self.find_var.get():
            self.info_var.set("")
            return
        if not matches:
            self.info_var.set("Tidak ada hasil")
            return
        for start, end in matches:
            self.text.tag_add(TAG_MATCH, start, end)

        target = None
        if not move and prev_start is not None:
            target = next((i for i, (s, _) in enumerate(matches) if s == prev_start), None)
        if target is None:
            target = next(
                (i for i, (s, _) in enumerate(matches) if self.text.compare(s, ">=", "insert")), 0
            )
        self._select(target, move)

    def _select(self, index: int, move: bool = True) -> None:
        self.current = index
        start, end = self.matches[index]
        self.text.tag_remove(TAG_CURRENT, "1.0", "end")
        self.text.tag_add(TAG_CURRENT, start, end)
        suffix = "+" if len(self.matches) >= MAX_MATCHES else ""
        self.info_var.set(f"{index + 1} dari {len(self.matches)}{suffix}")
        if move:
            self.text.mark_set("insert", start)
            self.text.see(start)

    def next_match(self) -> None:
        if self.matches:
            self._select((self.current + 1) % len(self.matches))

    def prev_match(self) -> None:
        if self.matches:
            self._select((self.current - 1) % len(self.matches))

    # -- replace --------------------------------------------------------------

    def replace_one(self) -> None:
        if not (0 <= self.current < len(self.matches)):
            return
        start, end = self.matches[self.current]
        replacement = self.replace_var.get()
        self.text.edit_separator()
        self.text.delete(start, end)
        self.text.insert(start, replacement)
        self.text.edit_separator()
        self.text.mark_set("insert", f"{start}+{len(replacement)}c")
        self.refresh()

    def replace_all(self) -> None:
        if not self.matches:
            return
        replacement = self.replace_var.get()
        total = len(self.matches)
        self.text.edit_separator()
        for start, end in reversed(self.matches):  # dari belakang agar indeks tidak bergeser
            self.text.delete(start, end)
            self.text.insert(start, replacement)
        self.text.edit_separator()
        self.refresh(move=False)
        self.info_var.set(f"{total} diganti")

    # -- internal -------------------------------------------------------------

    def _on_text_change(self, _event=None) -> None:
        if self.winfo_ismapped() and self._job is None:
            self._job = self.after(REFRESH_MS, lambda: self.refresh(move=False))

    def _cancel_job(self) -> None:
        if self._job is not None:
            try:
                self.after_cancel(self._job)
            except tk.TclError:
                pass
            self._job = None


_bars: Dict[tk.Text, FindBar] = {}


def _current_bar(create: bool) -> Optional[FindBar]:
    editor = get_workbench().get_editor_notebook().get_current_editor()
    if editor is None:
        return None
    text = editor.get_text_widget()
    for stale in [t for t in _bars if not t.winfo_exists()]:
        del _bars[stale]
    bar = _bars.get(text)
    if bar is None and create:
        bar = _bars[text] = FindBar(text)
    return bar


def _is_enabled() -> bool:
    try:
        from thonnycontrib.suite.registry import is_enabled
    except ImportError:
        return True
    return is_enabled("vscode_find")


def _open(with_replace: bool = False):
    if not _is_enabled():
        return None
    bar = _current_bar(create=True)
    if bar is not None:
        bar.show(with_replace)
    return "break"


def _step(forward: bool):
    if not _is_enabled():
        return None
    bar = _current_bar(create=False)
    if bar is None or not bar.winfo_ismapped():
        return _open()
    bar.next_match() if forward else bar.prev_match()
    return "break"

def _on_editor_text_created(event) -> None:
    text = event.text_widget
    tag = "VsFind" + str(text)
    if tag in text.bindtags():
        return
    text.bindtags((tag,) + text.bindtags())
    text.bind_class(tag, "<Control-h>", lambda e: _open(True))
    text.bind_class(tag, "<Control-H>", lambda e: _open(True))

def load_plugin() -> None:
    wb = get_workbench()
    wb.add_command(
        "vscode_find",
        "edit",
        "Find (VS Code style)",
        lambda: _open(False),
        default_sequence=select_sequence("<Control-f>", "<Command-f>"),
        extra_sequences=["<Control-Greek_phi>"],
    )
    wb.add_command(
        "vscode_replace",
        "edit",
        "Replace (VS Code style)",
        lambda: _open(True),
        default_sequence=select_sequence("<Control-h>", "<Command-Option-f>"),
    )
    wb.bind("<<CtrlFInText>>", lambda e: _open(False), True)
    wb.bind("<F3>", lambda e: _step(True), True)
    wb.bind("<Shift-F3>", lambda e: _step(False), True)
    wb.bind("EditorTextCreated", _on_editor_text_created, True)