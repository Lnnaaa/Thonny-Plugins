"""Cross-platform image clipboard helper (Windows PNG + CF_DIB, macOS, Linux)."""

import ctypes
import io
import os
import subprocess
import sys
import tempfile


def copy_image_to_clipboard(pil_image):
    """
    Copy a Pillow Image directly to the OS clipboard with alpha transparency.
    Returns (success: bool, message: str).
    """
    if sys.platform.startswith("win"):
        return _copy_windows(pil_image)
    elif sys.platform == "darwin":
        return _copy_macos(pil_image)
    else:
        return _copy_linux(pil_image)


def _alloc_global_mem(kernel32, data_bytes):
    GMEM_MOVEABLE = 0x0002
    h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data_bytes))
    if not h_mem:
        return None
    ptr = kernel32.GlobalLock(h_mem)
    if not ptr:
        kernel32.GlobalFree(h_mem)
        return None
    ctypes.memmove(ptr, data_bytes, len(data_bytes))
    kernel32.GlobalUnlock(h_mem)
    return h_mem


def _copy_windows(pil_image):
    from ctypes import wintypes
    from PIL import Image

    rgba_img = pil_image.convert("RGBA")
    png_buf = io.BytesIO()
    rgba_img.save(png_buf, format="PNG")
    png_data = png_buf.getvalue()

    # Fallback CF_DIB for legacy apps
    base = Image.new("RGBA", rgba_img.size, (30, 34, 42, 255))
    base.alpha_composite(rgba_img)
    dib_buf = io.BytesIO()
    base.convert("RGB").save(dib_buf, format="BMP")
    dib_data = dib_buf.getvalue()[14:]

    CF_DIB = 8
    kernel32 = ctypes.windll.kernel32
    user32 = ctypes.windll.user32

    kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
    kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalLock.restype = wintypes.LPVOID
    kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL]

    user32.RegisterClipboardFormatW.argtypes = [wintypes.LPCWSTR]
    user32.RegisterClipboardFormatW.restype = wintypes.UINT
    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.OpenClipboard.restype = wintypes.BOOL
    user32.EmptyClipboard.restype = wintypes.BOOL
    user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    user32.SetClipboardData.restype = wintypes.HANDLE
    user32.CloseClipboard.restype = wintypes.BOOL

    h_png = _alloc_global_mem(kernel32, png_data)
    h_dib = _alloc_global_mem(kernel32, dib_data)
    if not h_png or not h_dib:
        if h_png:
            kernel32.GlobalFree(h_png)
        if h_dib:
            kernel32.GlobalFree(h_dib)
        return False, "Gagal mengalokasikan memori clipboard Windows."

    if not user32.OpenClipboard(None):
        kernel32.GlobalFree(h_png)
        kernel32.GlobalFree(h_dib)
        return False, "Clipboard sedang dipakai aplikasi lain."

    try:
        user32.EmptyClipboard()
        cf_png = user32.RegisterClipboardFormatW("PNG")
        if cf_png and user32.SetClipboardData(cf_png, h_png):
            h_png = None
        if user32.SetClipboardData(CF_DIB, h_dib):
            h_dib = None
    finally:
        user32.CloseClipboard()
        if h_png:
            kernel32.GlobalFree(h_png)
        if h_dib:
            kernel32.GlobalFree(h_dib)

    return True, "Gambar berhasil disalin ke Clipboard (PNG RGBA + DIB)!"


def _copy_macos(pil_image):
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = tmp.name
    try:
        pil_image.save(tmp_path, format="PNG")
        script = f'set the clipboard to (read (POSIX file "{tmp_path}") as «class PNGf»)'
        subprocess.run(["osascript", "-e", script], check=True)
        return True, "Gambar berhasil disalin ke Clipboard!"
    except Exception as exc:
        return False, f"Gagal menyalin ke clipboard macOS: {exc}"
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def _copy_linux(pil_image):
    buf = io.BytesIO()
    pil_image.save(buf, format="PNG")
    png_bytes = buf.getvalue()

    for cmd in (
        ["wl-copy", "--type", "image/png"],
        ["xclip", "-selection", "clipboard", "-t", "image/png"],
    ):
        try:
            subprocess.run(cmd, input=png_bytes, check=True)
            return True, "Gambar berhasil disalin ke Clipboard!"
        except (FileNotFoundError, subprocess.CalledProcessError):
            continue

    return False, "Install 'xclip' atau 'wl-clipboard' di Linux untuk menyalin gambar."
