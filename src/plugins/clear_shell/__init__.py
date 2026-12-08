from thonny import get_shell, get_workbench

# \x0c = hasil "cls" di Windows, ESC[2J/ESC[3J = hasil "clear" di Linux/Mac
CLEAR_CODES = ("\x0c", "\x1b[2J", "\x1b[3J")


def _on_program_output(msg):
    if getattr(msg, "stream_name", None) != "stdout":
        return

    data = msg.data
    positions = [(data.rfind(code), len(code)) for code in CLEAR_CODES if code in data]
    if not positions:
        return

    shell = get_shell()
    if shell is None:
        return

    last, length = max(positions)
    tail = data[last + length:].replace("\x1b[H", "")
    text = shell.text

    # Hapus semua output program yang sedang berjalan
    text._applied_io_events = []
    text._queued_io_events = []
    text.direct_delete("command_io_start", "output_end")

    # Tulis ulang teks yang datang setelah kode clear (jika ada)
    if tail:
        text._insert_text_directly(tail, ("io", "stdout"))
    text.mark_set("output_end", text.index("end-1c"))


def load_plugin():
    get_workbench().bind("ProgramOutput", _on_program_output, True)