import os
import platform
import shutil
import subprocess
import sys
import threading
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

BASE_DIR = Path(__file__).resolve().parent
PLUGINS_SRC = BASE_DIR / "src" / "plugins"
SUITE_SRC = BASE_DIR / "src" / "suite"

PLUGIN_DEPS = {
    "discord_rpc": ["pypresence>=4.6.2"],
    "drag-and-drop": ["tkinterdnd2>=0.6.3"],
    "shell-vscode": ["pyte>=0.8.2", "wcwidth>=0.9.2"]
    + (["pywinpty>=3.0.5"] if platform.system() == "Windows" else []),
}

ALL_DEPS = [
    "pypresence>=4.6.2",
    "tkinterdnd2>=0.6.3",
    "pyte>=0.8.2",
    "wcwidth>=0.9.2",
] + (["pywinpty>=3.0.5"] if platform.system() == "Windows" else [])

TRANSLATIONS = {
    "EN": {
        "title": "Thonny VS Code Suite - Setup",
        "header": "Thonny VS Code Suite Installer",
        "dir_frame": "Thonny Plugins Directory",
        "browse": "Browse...",
        "mode_frame": "Installation Mode",
        "mode_suite": "Suite (All-in-One) — Install all plugins at once",
        "mode_plugins": "Custom Plugins — Select individual plugins",
        "plugins_frame": "Select Plugins",
        "select_all": "Select All",
        "deselect_all": "Deselect All",
        "deps_cb": "Install required Python packages via pip (pypresence, tkinterdnd2, pyte, pywinpty, wcwidth)",
        "install_btn": "Install",
        "warn_title": "Warning",
        "warn_no_plugin": "Please select at least one plugin to install.",
        "err_title": "Error",
        "err_pip": "Failed to install dependencies. Check the log below.",
        "done_title": "Success",
        "done_msg": "Installation complete! Please restart Thonny.",
        "log_done": "Done! Please restart Thonny.",
        "not_found": "Folder not found: {}",
    },
    "ID": {
        "title": "Thonny VS Code Suite - Setup",
        "header": "Installer Thonny VS Code Suite",
        "dir_frame": "Direktori Plugin Thonny",
        "browse": "Pilih...",
        "mode_frame": "Mode Instalasi",
        "mode_suite": "Suite (All-in-One) — Install semua plugin sekaligus",
        "mode_plugins": "Custom Plugins — Pilih plugin satuan",
        "plugins_frame": "Pilih Plugin",
        "select_all": "Pilih Semua",
        "deselect_all": "Hapus Pilihan",
        "deps_cb": "Install paket Python yang dibutuhkan via pip (pypresence, tkinterdnd2, pyte, pywinpty, wcwidth)",
        "install_btn": "Install",
        "warn_title": "Peringatan",
        "warn_no_plugin": "Pilih minimal satu plugin untuk diinstall.",
        "err_title": "Error",
        "err_pip": "Gagal menginstall dependensi. Cek log di bawah.",
        "done_title": "Berhasil",
        "done_msg": "Instalasi selesai! Silakan restart Thonny.",
        "log_done": "Selesai! Silakan restart Thonny.",
        "not_found": "Folder tidak ditemukan: {}",
    },
}


def get_default_thonny_plugins_dir() -> Path:
    system = platform.system()
    if system == "Windows":
        appdata = os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming"))
        return Path(appdata) / "Thonny" / "plugins"
    if system == "Darwin":
        return Path.home() / "Library" / "Thonny" / "plugins"
    return Path.home() / ".config" / "Thonny" / "plugins"


def copy_plugin_dir(src: Path, dst: Path, ignore_extra: tuple[str, ...] = ()) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(
        src,
        dst,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", *ignore_extra),
    )


def copy_suite_dir(target_suite_dir: Path) -> None:
    copy_plugin_dir(SUITE_SRC, target_suite_dir, ignore_extra=("plugins",))
    plugins_dst = target_suite_dir / "plugins"
    plugins_dst.mkdir(parents=True, exist_ok=True)
    (plugins_dst / "__init__.py").touch()
    rename_map = {"drag-and-drop": "drag_and_drop", "shell-vscode": "shell_vscode"}
    for item in PLUGINS_SRC.iterdir():
        if item.is_dir():
            dest_name = rename_map.get(item.name, item.name)
            copy_plugin_dir(item, plugins_dst / dest_name)


class ThonnyPluginInstallerUI(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.lang_var = tk.StringVar(value="EN")
        self.mode_var = tk.StringVar(value="suite")
        self.install_deps_var = tk.BooleanVar(value=True)
        self.target_dir_var = tk.StringVar(value=str(get_default_thonny_plugins_dir()))
        self.plugin_vars: dict[str, tk.BooleanVar] = {}

        self.geometry("620x620")
        self.resizable(True, True)
        self._build_ui()
        self._apply_language()
        self._toggle_mode()

    def _t(self, key: str) -> str:
        return TRANSLATIONS[self.lang_var.get()][key]

    def _build_ui(self) -> None:
        pad = {"padx": 12, "pady": 6}

        top_bar = ttk.Frame(self)
        top_bar.pack(fill="x", padx=12, pady=(12, 4))

        self.header_lbl = ttk.Label(top_bar, font=("Segoe UI", 14, "bold"))
        self.header_lbl.pack(side="left")

        lang_frame = ttk.Frame(top_bar)
        lang_frame.pack(side="right")
        ttk.Label(lang_frame, text="Language:").pack(side="left", padx=(0, 4))
        lang_combo = ttk.Combobox(
            lang_frame,
            textvariable=self.lang_var,
            values=["EN", "ID"],
            state="readonly",
            width=5,
        )
        lang_combo.pack(side="left")
        lang_combo.bind("<<ComboboxSelected>>", lambda _e: self._apply_language())

        # Target directory
        self.dir_frame = ttk.LabelFrame(self)
        self.dir_frame.pack(fill="x", **pad)
        ttk.Entry(self.dir_frame, textvariable=self.target_dir_var).pack(
            side="left", fill="x", expand=True, padx=(8, 4), pady=8
        )
        self.browse_btn = ttk.Button(self.dir_frame, command=self._browse_dir)
        self.browse_btn.pack(side="right", padx=(4, 8), pady=8)

        # Install mode
        self.mode_frame = ttk.LabelFrame(self)
        self.mode_frame.pack(fill="x", **pad)
        self.suite_rb = ttk.Radiobutton(
            self.mode_frame,
            variable=self.mode_var,
            value="suite",
            command=self._toggle_mode,
        )
        self.suite_rb.pack(anchor="w", padx=8, pady=(6, 2))
        self.plugins_rb = ttk.Radiobutton(
            self.mode_frame,
            variable=self.mode_var,
            value="plugins",
            command=self._toggle_mode,
        )
        self.plugins_rb.pack(anchor="w", padx=8, pady=(2, 6))

        # Plugin selection
        self.plugins_frame = ttk.LabelFrame(self)
        self.plugins_frame.pack(fill="x", **pad)

        btn_row = ttk.Frame(self.plugins_frame)
        btn_row.pack(fill="x", padx=8, pady=(4, 2))
        self.select_all_btn = ttk.Button(
            btn_row, command=lambda: self._set_all(True)
        )
        self.select_all_btn.pack(side="left", padx=(0, 6))
        self.deselect_all_btn = ttk.Button(
            btn_row, command=lambda: self._set_all(False)
        )
        self.deselect_all_btn.pack(side="left")

        grid = ttk.Frame(self.plugins_frame)
        grid.pack(fill="x", padx=8, pady=4)
        available = (
            sorted([p.name for p in PLUGINS_SRC.iterdir() if p.is_dir()])
            if PLUGINS_SRC.exists()
            else []
        )

        for idx, name in enumerate(available):
            var = tk.BooleanVar(value=True)
            self.plugin_vars[name] = var
            cb = ttk.Checkbutton(grid, text=name, variable=var)
            cb.grid(row=idx // 3, column=idx % 3, sticky="w", padx=8, pady=2)

        # Dependencies option
        self.deps_cb = ttk.Checkbutton(self, variable=self.install_deps_var)
        self.deps_cb.pack(anchor="w", padx=14, pady=2)

        # Action button (packed at bottom first so it's always visible)
        self.install_btn = ttk.Button(self, command=self._start_install)
        self.install_btn.pack(side="bottom", pady=(0, 12))

        # Log output
        self.log_box = scrolledtext.ScrolledText(self, height=8, state="disabled")
        self.log_box.pack(fill="both", expand=True, **pad)

    def _apply_language(self) -> None:
        self.title(self._t("title"))
        self.header_lbl.configure(text=self._t("header"))
        self.dir_frame.configure(text=self._t("dir_frame"))
        self.browse_btn.configure(text=self._t("browse"))
        self.mode_frame.configure(text=self._t("mode_frame"))
        self.suite_rb.configure(text=self._t("mode_suite"))
        self.plugins_rb.configure(text=self._t("mode_plugins"))
        self.plugins_frame.configure(text=self._t("plugins_frame"))
        self.select_all_btn.configure(text=self._t("select_all"))
        self.deselect_all_btn.configure(text=self._t("deselect_all"))
        self.deps_cb.configure(text=self._t("deps_cb"))
        self.install_btn.configure(text=self._t("install_btn"))

    def _browse_dir(self) -> None:
        chosen = filedialog.askdirectory(initialdir=self.target_dir_var.get())
        if chosen:
            self.target_dir_var.set(chosen)

    def _set_all(self, value: bool) -> None:
        for var in self.plugin_vars.values():
            var.set(value)

    def _toggle_mode(self) -> None:
        state = "normal" if self.mode_var.get() == "plugins" else "disabled"
        for child in self.plugins_frame.winfo_children():
            for sub in child.winfo_children():
                try:
                    sub.configure(state=state)
                except tk.TclError:
                    pass

    def _log(self, msg: str) -> None:
        def _append() -> None:
            self.log_box.configure(state="normal")
            self.log_box.insert("end", msg + "\n")
            self.log_box.see("end")
            self.log_box.configure(state="disabled")

        self.after(0, _append)

    def _start_install(self) -> None:
        self.install_btn.configure(state="disabled")
        threading.Thread(target=self._run_install, daemon=True).start()

    def _run_install(self) -> None:
        try:
            target_base = Path(self.target_dir_var.get()) / "thonnycontrib"
            target_base.mkdir(parents=True, exist_ok=True)
            deps_to_install: set[str] = set()

            if self.mode_var.get() == "suite":
                if not SUITE_SRC.exists():
                    raise FileNotFoundError(self._t("not_found").format(SUITE_SRC))
                self._log(f"Installing Suite -> {target_base / 'suite'}")
                copy_suite_dir(target_base / "suite")
                deps_to_install.update(ALL_DEPS)
            else:
                selected = [name for name, var in self.plugin_vars.items() if var.get()]
                if not selected:
                    self.after(
                        0,
                        lambda: messagebox.showwarning(
                            self._t("warn_title"), self._t("warn_no_plugin")
                        ),
                    )
                    return
                for name in selected:
                    self._log(f"Installing {name} -> {target_base / name}")
                    copy_plugin_dir(PLUGINS_SRC / name, target_base / name)
                    deps_to_install.update(PLUGIN_DEPS.get(name, []))

            if self.install_deps_var.get() and deps_to_install:
                pkgs = sorted(deps_to_install)
                self._log(f"Installing dependencies: {', '.join(pkgs)}")
                proc = subprocess.run(
                    [sys.executable, "-m", "pip", "install", *pkgs],
                    capture_output=True,
                    text=True,
                )
                if proc.stdout:
                    self._log(proc.stdout.strip())
                if proc.returncode != 0:
                    self._log(f"[ERROR] pip install failed:\n{proc.stderr}")
                    self.after(
                        0,
                        lambda: messagebox.showerror(
                            self._t("err_title"), self._t("err_pip")
                        ),
                    )
                    return

            self._log(self._t("log_done"))
            self.after(
                0,
                lambda: messagebox.showinfo(
                    self._t("done_title"), self._t("done_msg")
                ),
            )
        except Exception as exc:
            self._log(f"[ERROR] {exc}")
            self.after(
                0, lambda: messagebox.showerror(self._t("err_title"), str(exc))
            )
        finally:
            self.after(0, lambda: self.install_btn.configure(state="normal"))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        from setuptools import setup

        setup()
    else:
        app = ThonnyPluginInstallerUI()
        app.mainloop()
