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


def get_default_thonny_plugins_dir() -> Path:
    system = platform.system()
    if system == "Windows":
        appdata = os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming"))
        return Path(appdata) / "Thonny" / "plugins"
    if system == "Darwin":
        return Path.home() / "Library" / "Thonny" / "plugins"
    return Path.home() / ".config" / "Thonny" / "plugins"


def copy_plugin_dir(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(
        src,
        dst,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"),
    )


class ThonnyPluginInstallerUI(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Thonny VS Code Suite - Setup")
        self.geometry("620x620")
        self.resizable(True, True)

        self.mode_var = tk.StringVar(value="suite")
        self.install_deps_var = tk.BooleanVar(value=True)
        self.target_dir_var = tk.StringVar(value=str(get_default_thonny_plugins_dir()))
        self.plugin_vars: dict[str, tk.BooleanVar] = {}

        self._build_ui()
        self._toggle_mode()

    def _build_ui(self) -> None:
        pad = {"padx": 12, "pady": 6}

        header = ttk.Label(
            self,
            text="Thonny VS Code Suite Installer",
            font=("Segoe UI", 14, "bold"),
        )
        header.pack(anchor="w", padx=12, pady=(12, 4))

        # Target directory
        dir_frame = ttk.LabelFrame(self, text="Thonny Plugins Directory")
        dir_frame.pack(fill="x", **pad)
        ttk.Entry(dir_frame, textvariable=self.target_dir_var).pack(
            side="left", fill="x", expand=True, padx=(8, 4), pady=8
        )
        ttk.Button(dir_frame, text="Browse...", command=self._browse_dir).pack(
            side="right", padx=(4, 8), pady=8
        )

        # Install mode
        mode_frame = ttk.LabelFrame(self, text="Installation Mode")
        mode_frame.pack(fill="x", **pad)
        ttk.Radiobutton(
            mode_frame,
            text="Suite (All-in-One) — Install semua plugin sekaligus",
            variable=self.mode_var,
            value="suite",
            command=self._toggle_mode,
        ).pack(anchor="w", padx=8, pady=(6, 2))
        ttk.Radiobutton(
            mode_frame,
            text="Custom Plugins — Pilih plugin satuan",
            variable=self.mode_var,
            value="plugins",
            command=self._toggle_mode,
        ).pack(anchor="w", padx=8, pady=(2, 6))

        # Plugin selection
        self.plugins_frame = ttk.LabelFrame(self, text="Pilih Plugin")
        self.plugins_frame.pack(fill="x", **pad)

        btn_row = ttk.Frame(self.plugins_frame)
        btn_row.pack(fill="x", padx=8, pady=(4, 2))
        ttk.Button(btn_row, text="Select All", command=lambda: self._set_all(True)).pack(
            side="left", padx=(0, 6)
        )
        ttk.Button(btn_row, text="Deselect All", command=lambda: self._set_all(False)).pack(
            side="left"
        )

        grid = ttk.Frame(self.plugins_frame)
        grid.pack(fill="x", padx=8, pady=4)
        available = sorted(
            [p.name for p in PLUGINS_SRC.iterdir() if p.is_dir()]
        ) if PLUGINS_SRC.exists() else []

        for idx, name in enumerate(available):
            var = tk.BooleanVar(value=True)
            self.plugin_vars[name] = var
            cb = ttk.Checkbutton(grid, text=name, variable=var)
            cb.grid(row=idx // 3, column=idx % 3, sticky="w", padx=8, pady=2)

        # Dependencies option
        ttk.Checkbutton(
            self,
            text="Install required Python packages via pip (pypresence, tkinterdnd2, pyte, pywinpty, wcwidth)",
            variable=self.install_deps_var,
        ).pack(anchor="w", padx=14, pady=2)

        # Action button (packed at bottom first so it's always visible)
        self.install_btn = ttk.Button(self, text="Install", command=self._start_install)
        self.install_btn.pack(side="bottom", pady=(0, 12))

        # Log output
        self.log_box = scrolledtext.ScrolledText(self, height=8, state="disabled")
        self.log_box.pack(fill="both", expand=True, **pad)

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
                    raise FileNotFoundError(f"Folder tidak ditemukan: {SUITE_SRC}")
                self._log(f"Installing Suite -> {target_base / 'suite'}")
                copy_plugin_dir(SUITE_SRC, target_base / "suite")
                deps_to_install.update(ALL_DEPS)
            else:
                selected = [name for name, var in self.plugin_vars.items() if var.get()]
                if not selected:
                    self.after(
                        0,
                        lambda: messagebox.showwarning(
                            "Peringatan", "Pilih minimal satu plugin untuk diinstall."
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
                            "Error", "Gagal menginstall dependensi. Cek log di bawah."
                        ),
                    )
                    return

            self._log("Selesai! Silakan restart Thonny.")
            self.after(
                0,
                lambda: messagebox.showinfo(
                    "Berhasil", "Instalasi selesai! Silakan restart Thonny."
                ),
            )
        except Exception as exc:
            self._log(f"[ERROR] {exc}")
            self.after(0, lambda: messagebox.showerror("Error", str(exc)))
        finally:
            self.after(0, lambda: self.install_btn.configure(state="normal"))


if __name__ == "__main__":
    app = ThonnyPluginInstallerUI()
    app.mainloop()
