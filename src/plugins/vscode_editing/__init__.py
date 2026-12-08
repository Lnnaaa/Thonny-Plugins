from thonny import get_workbench

OPEN_TO_CLOSE = {"(": ")", "[": "]", "{": "}", '"': '"', "'": "'"}
BRACKETS = {"(": ")", "[": "]", "{": "}"}
CLOSERS = set(OPEN_TO_CLOSE.values())
QUOTES = "\"'"
# Sama seperti autoCloseBefore di VS Code: hanya auto-close jika karakter
# berikutnya kosong/spasi/penutup.
AUTO_CLOSE_BEFORE = set(";:.,=)]}> \t\n")
STRING_PREFIX = set("rRbBfFuU")
AC_TAG = "autoclose_char"  # menandai penutup yang disisipkan otomatis


def _is_typing(event):
    ch = event.char
    if not ch or len(ch) != 1 or ch < " " or ch == "\x7f":
        return False
    ctrl = bool(event.state & 0x4)
    alt = bool(event.state & 0x20000)
    # Ctrl saja / Alt saja diabaikan; Ctrl+Alt (AltGr) tetap diproses
    return ctrl == alt


def _next_char(text):
    return text.get("insert", "insert+1c")


def _prev_char(text):
    return text.get("insert-1c", "insert")


def _next_is_auto(text, ch):
    return _next_char(text) == ch and AC_TAG in text.tag_names("insert")


def _context(text):
    """Return None (kode), 'string', atau 'comment' pada posisi kursor."""
    src = text.get("1.0", "insert")
    i, n = 0, len(src)
    state = None  # None | "#" | delimiter string
    while i < n:
        c = src[i]
        if state is None:
            if c == "#":
                state = "#"
                i += 1
            elif c in QUOTES:
                if src.startswith(c * 3, i):
                    state = c * 3
                    i += 3
                else:
                    state = c
                    i += 1
            else:
                i += 1
        elif state == "#":
            if c == "\n":
                state = None
            i += 1
        else:
            if c == "\\":
                i += 2
            elif src.startswith(state, i):
                i += len(state)
                state = None
            elif c == "\n" and len(state) == 1:
                state = None
                i += 1
            else:
                i += 1
    if state is None:
        return None
    return "comment" if state == "#" else "string"


def _put(text, opener, closer):
    text.edit_separator()
    text.insert("insert", opener)
    text.tag_remove(AC_TAG, "insert-1c", "insert")
    text.insert("insert", closer, (AC_TAG,))
    text.mark_set("insert", "insert-%dc" % len(closer))
    text.edit_separator()


def _surround(text, ch):
    first = text.index("sel.first")
    last = text.index("sel.last")
    selected = text.get(first, last)
    text.edit_separator()
    text.delete(first, last)
    text.insert(first, ch + selected + OPEN_TO_CLOSE[ch])
    start = text.index("%s+1c" % first)
    end = text.index("%s+%dc" % (start, len(selected)))
    text.tag_remove(AC_TAG, first, "%s+1c" % end)
    text.tag_remove("sel", "1.0", "end")
    text.tag_add("sel", start, end)
    text.mark_set("insert", end)
    text.edit_separator()
    return "break"


def _on_key_press(event):
    text = event.widget
    if not _is_typing(event):
        return None
    ch = event.char

    # 1. Auto-surround: blok teks dibungkus pasangan, seleksi tetap
    if ch in OPEN_TO_CLOSE and text.tag_ranges("sel"):
        return _surround(text, ch)

    # 2. Type-over: hanya untuk penutup yang disisipkan otomatis
    if ch in CLOSERS and _next_is_auto(text, ch):
        text.mark_set("insert", "insert+1c")
        return "break"

    if ch not in OPEN_TO_CLOSE:
        return None

    nxt = _next_char(text)
    prev = _prev_char(text)

    # 3. Aturan autoCloseBefore
    if nxt and nxt not in AUTO_CLOSE_BEFORE:
        return None

    if ch in BRACKETS:
        _put(text, ch, BRACKETS[ch])
        return "break"

    # 4. Kutip
    if _context(text) is not None:  # di dalam string atau komentar
        return None

    before = text.get("insert-3c", "insert")
    if before[-2:] == ch * 2 and not (len(before) == 3 and before[0] == ch):
        _put(text, ch, ch * 3)  # kutip tiga: """|"""
        return "break"

    if prev == ch:
        return None

    if prev.isalnum() or prev == "_":
        pp = text.get("insert-2c", "insert-1c")
        is_prefix = prev in STRING_PREFIX and not (pp.isalnum() or pp == "_")
        if not is_prefix:  # mis. don't, x'
            return None

    _put(text, ch, ch)
    return "break"


def _on_backspace(event):
    text = event.widget
    if text.tag_ranges("sel"):
        return None
    prev = _prev_char(text)
    closer = OPEN_TO_CLOSE.get(prev)
    if not closer or not _next_is_auto(text, closer):
        return None

    text.edit_separator()
    if (
        prev in QUOTES
        and text.get("insert-3c", "insert") == prev * 3
        and text.get("insert", "insert+3c") == prev * 3
        and AC_TAG in text.tag_names("insert+2c")
    ):
        text.delete("insert-3c", "insert+3c")  # hapus pasangan kutip tiga utuh
    else:
        text.delete("insert-1c", "insert+1c")
    text.edit_separator()
    return "break"


def _on_return(event):
    text = event.widget
    if text.tag_ranges("sel"):
        return None
    prev = _prev_char(text)
    if prev not in BRACKETS or BRACKETS[prev] != _next_char(text):
        return None

    line_no = int(text.index("insert").split(".")[0])
    line = text.get("%d.0" % line_no, "%d.end" % line_no)
    indent = line[: len(line) - len(line.lstrip(" \t"))]
    unit = "\t" if "\t" in indent else "    "

    text.edit_separator()
    text.insert("insert", "\n" + indent + unit + "\n" + indent)
    closer_pos = "%d.%d" % (line_no + 2, len(indent))
    text.tag_remove(AC_TAG, closer_pos, "%s+1c" % closer_pos)
    text.mark_set("insert", "%d.%d" % (line_no + 1, len(indent + unit)))
    text.see("insert")
    text.edit_separator()
    return "break"


def _on_autocompletion_inserted(event):
    text = getattr(event, "text_widget", None)
    name = getattr(event, "completed_name", "") or ""
    if text is None or not name.endswith("("):
        return
    # Hanya editor yang memakai plugin ini (bukan Shell)
    if ("AutoClose" + str(text)) not in text.bindtags():
        return

    nxt = _next_char(text)
    if nxt and nxt not in AUTO_CLOSE_BEFORE:
        return
    if nxt == ")":
        # Hindari "print()" jadi "print())" saat ")" sudah ada.
        # Tapi "foo(pr|)" tetap perlu ")" baru.
        line = text.get("insert linestart", "insert lineend")
        if line.count("(") <= line.count(")"):
            return

    text.insert("insert", ")", (AC_TAG,))
    text.mark_set("insert", "insert-1c")

def _line_of(index):
    return int(str(index).split(".")[0])


def _shift(index, delta):
    line, col = str(index).split(".")
    return "%d.%s" % (int(line) + delta, col)


def _move_lines(text, delta):
    """Pindahkan baris kursor / baris yang diblok ke atas (-1) atau bawah (+1)."""
    if text.tag_ranges("sel"):
        sel_first = text.index("sel.first")
        sel_last = text.index("sel.last")
    else:
        sel_first = sel_last = None
    cursor = text.index("insert")

    if sel_first:
        first = _line_of(sel_first)
        last = _line_of(sel_last)
        # Seleksi berakhir di kolom 0 baris berikutnya: baris itu tidak ikut
        if int(str(sel_last).split(".")[1]) == 0 and last > first:
            last -= 1
    else:
        first = last = _line_of(cursor)

    total = _line_of(text.index("end-1c"))
    if delta < 0 and first <= 1:
        return "break"
    if delta > 0 and last >= total:
        return "break"

    block = text.get("%d.0" % first, "%d.end" % last)
    if delta < 0:
        other_no = first - 1
        start = "%d.0" % other_no
        end = "%d.end" % last
        other = text.get(start, "%d.end" % other_no)
        new = block + "\n" + other
    else:
        other_no = last + 1
        start = "%d.0" % first
        end = "%d.end" % other_no
        other = text.get("%d.0" % other_no, end)
        new = other + "\n" + block

    text.edit_separator()
    text.delete(start, end)
    text.insert(start, new)
    text.tag_remove(AC_TAG, start, end)

    if sel_first:
        text.tag_remove("sel", "1.0", "end")
        text.tag_add("sel", _shift(sel_first, delta), _shift(sel_last, delta))
    text.mark_set("insert", _shift(cursor, delta))
    text.see("insert")
    text.edit_separator()
    return "break"


def _on_move_up(event):
    return _move_lines(event.widget, -1)


def _on_move_down(event):
    return _move_lines(event.widget, 1)

def _selected_lines(text):
    """Return (first, last, sel_first, sel_last, cursor); sel_* = None tanpa blok."""
    cursor = text.index("insert")
    if text.tag_ranges("sel"):
        sel_first = text.index("sel.first")
        sel_last = text.index("sel.last")
        first = _line_of(sel_first)
        last = _line_of(sel_last)
        # Seleksi berakhir di kolom 0 baris berikutnya: baris itu tidak ikut
        if int(str(sel_last).split(".")[1]) == 0 and last > first:
            last -= 1
        return first, last, sel_first, sel_last, cursor
    line = _line_of(cursor)
    return line, line, None, None, cursor


def _restore(text, sel_first, sel_last, cursor, delta):
    text.tag_remove("sel", "1.0", "end")
    if sel_first:
        text.tag_add("sel", _shift(sel_first, delta), _shift(sel_last, delta))
    text.mark_set("insert", _shift(cursor, delta))
    text.see("insert")


def _duplicate_lines(text, delta):
    """Shift+Alt+Up (-1) / Shift+Alt+Down (+1): salin baris; kursor ikut ke salinan."""
    first, last, sel_first, sel_last, cursor = _selected_lines(text)
    block = text.get("%d.0" % first, "%d.end" % last)
    count = last - first + 1

    text.edit_separator()
    if delta < 0:
        text.insert("%d.0" % first, block + "\n")
        text.tag_remove(AC_TAG, "%d.0" % first, "%d.end" % last)
        _restore(text, sel_first, sel_last, cursor, 0)
    else:
        text.insert("%d.end" % last, "\n" + block)
        text.tag_remove(AC_TAG, "%d.0" % (last + 1), "%d.end" % (last + count))
        _restore(text, sel_first, sel_last, cursor, count)
    text.edit_separator()
    return "break"


def _delete_lines(text):
    """Ctrl+Shift+K: hapus baris kursor / semua baris yang tersentuh blok."""
    first, last, sel_first, sel_last, cursor = _selected_lines(text)
    col = int(str(cursor).split(".")[1])
    total = _line_of(text.index("end-1c"))

    text.edit_separator()
    if last < total:
        text.delete("%d.0" % first, "%d.0" % (last + 1))
    elif first > 1:
        text.delete("%d.end" % (first - 1), "%d.end" % last)
    else:
        text.delete("1.0", "end-1c")
    text.tag_remove("sel", "1.0", "end")

    new_total = _line_of(text.index("end-1c"))
    line = min(first, new_total)
    line_len = len(text.get("%d.0" % line, "%d.end" % line))
    text.mark_set("insert", "%d.%d" % (line, min(col, line_len)))
    text.see("insert")
    text.edit_separator()
    return "break"


def _insert_line(text, below):
    """Ctrl+Enter (below=True) / Ctrl+Shift+Enter (below=False)."""
    line = _line_of(text.index("insert"))
    content = text.get("%d.0" % line, "%d.end" % line)
    indent = content[: len(content) - len(content.lstrip(" \t"))]
    unit = "\t" if "\t" in indent else "    "
    # Baris di bawah blok yang diawali ":" (def, if, for, ...) diberi indentasi tambahan
    if below and content.split("#")[0].rstrip().endswith(":"):
        indent += unit

    text.edit_separator()
    text.tag_remove("sel", "1.0", "end")
    if below:
        text.insert("%d.end" % line, "\n" + indent)
        text.mark_set("insert", "%d.end" % (line + 1))
    else:
        text.insert("%d.0" % line, indent + "\n")
        text.mark_set("insert", "%d.end" % line)
    text.see("insert")
    text.edit_separator()
    return "break"

_line_clip = {"text": None}  # isi clipboard yang berasal dari salin/potong baris


def _plain(handler):
    """Abaikan Ctrl+Shift+huruf (misalnya Ctrl+Shift+C), biarkan default Thonny."""

    def wrapper(event):
        if event.state & 0x1:
            return None
        return handler(event)

    return wrapper


def _select_line(text):
    """Ctrl+L: pilih baris kursor; ditekan lagi memperluas satu baris ke bawah."""
    first, last, sel_first, sel_last, cursor = _selected_lines(text)
    total = _line_of(text.index("end-1c"))
    end_line = last + (2 if sel_first else 1)
    end = "end-1c" if end_line > total else "%d.0" % end_line

    text.tag_remove("sel", "1.0", "end")
    text.tag_add("sel", "%d.0" % first, end)
    text.mark_set("insert", end)
    text.see("insert")
    return "break"


def _toggle_comment(text):
    """Ctrl+/: beri/lepas '# ' pada baris kursor atau semua baris yang tersentuh blok."""
    first, last, sel_first, sel_last, cursor = _selected_lines(text)
    numbers = list(range(first, last + 1))
    lines = [text.get("%d.0" % n, "%d.end" % n) for n in numbers]
    body = [ln for ln in lines if ln.strip()]
    if not body:
        return "break"

    text.edit_separator()
    if sel_first:
        text.mark_set("_ac_a", sel_first)
        text.mark_set("_ac_b", sel_last)

    if all(ln.lstrip().startswith("#") for ln in body):
        for n, ln in zip(numbers, lines):
            if not ln.strip():
                continue
            pos = len(ln) - len(ln.lstrip(" \t"))
            cut = 2 if ln[pos : pos + 2] == "# " else 1
            text.delete("%d.%d" % (n, pos), "%d.%d" % (n, pos + cut))
    else:
        col = min(len(ln) - len(ln.lstrip(" \t")) for ln in body)
        for n, ln in zip(numbers, lines):
            if ln.strip():
                text.insert("%d.%d" % (n, col), "# ")

    if sel_first:
        text.tag_remove("sel", "1.0", "end")
        text.tag_add("sel", "_ac_a", "_ac_b")
        text.mark_unset("_ac_a")
        text.mark_unset("_ac_b")
    text.edit_separator()
    return "break"


def _copy_line(text, cut):
    """Ctrl+C / Ctrl+X tanpa blok: salin/potong seluruh baris kursor."""
    if text.tag_ranges("sel"):
        return None  # ada blok: perilaku bawaan Thonny
    line = _line_of(text.index("insert"))
    payload = text.get("%d.0" % line, "%d.end" % line) + "\n"
    text.clipboard_clear()
    text.clipboard_append(payload)
    _line_clip["text"] = payload
    if cut:
        _delete_lines(text)
    return "break"


def _on_select_line(event):
    return _select_line(event.widget)


def _on_toggle_comment(event):
    return _toggle_comment(event.widget)


def _on_copy(event):
    return _copy_line(event.widget, False)


def _on_cut(event):
    return _copy_line(event.widget, True)


def _on_paste(event):
    """Ctrl+V: tempel baris utuh DI ATAS baris kursor, hanya untuk hasil salin baris."""
    text = event.widget
    payload = _line_clip["text"]
    if not payload or text.tag_ranges("sel"):
        return None
    try:
        if text.clipboard_get() != payload:
            return None
    except Exception:
        return None

    cursor = text.index("insert")
    line = _line_of(cursor)
    text.edit_separator()
    text.insert("%d.0" % line, payload)
    text.mark_set("insert", _shift(cursor, 1))
    text.see("insert")
    text.edit_separator()
    return "break"

def _on_editor_text_created(event):
    text = event.text_widget
    # Tag binding kustom ditaruh PALING DEPAN agar handler ini jalan
    # sebelum handler bawaan Thonny (terutama untuk Enter).
    tag = "AutoClose" + str(text)
    if tag in text.bindtags():
        return  # cegah binding ganda pada widget yang sama
    text.bindtags((tag,) + text.bindtags())
    text.bind_class(tag, "<KeyPress>", _on_key_press)
    text.bind_class(tag, "<BackSpace>", _on_backspace)
    text.bind_class(tag, "<Return>", _on_return)
    text.bind_class(tag, "<Alt-Up>", _on_move_up)
    text.bind_class(tag, "<Alt-Down>", _on_move_down)
    text.bind_class(tag, "<Shift-Alt-Up>", lambda e: _duplicate_lines(e.widget, -1))
    text.bind_class(tag, "<Shift-Alt-Down>", lambda e: _duplicate_lines(e.widget, 1))
    text.bind_class(tag, "<Control-Shift-K>", lambda e: _delete_lines(e.widget))
    text.bind_class(tag, "<Control-Shift-k>", lambda e: _delete_lines(e.widget))
    text.bind_class(tag, "<Control-Return>", lambda e: _insert_line(e.widget, True))
    text.bind_class(tag, "<Control-Shift-Return>", lambda e: _insert_line(e.widget, False))
    for key, handler in (
        ("l", _on_select_line),
        ("c", _on_copy),
        ("x", _on_cut),
        ("v", _on_paste),
    ):
        wrapped = _plain(handler)
        text.bind_class(tag, "<Control-%s>" % key, wrapped)
        text.bind_class(tag, "<Control-%s>" % key.upper(), wrapped)
    text.bind_class(tag, "<Control-slash>", _on_toggle_comment)
    text.bind_class(tag, "<Control-KP_Divide>", _on_toggle_comment)

def load_plugin():
    get_workbench().bind("EditorTextCreated", _on_editor_text_created, True)
    get_workbench().bind("AutocompletionInserted", _on_autocompletion_inserted, True)