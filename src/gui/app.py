"""Main Tkinter/TTK application shell for Resume & Keyword ATS Matcher Utility."""

from __future__ import annotations

import queue
import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from src.gui.components.score_dashboard import ScoreDashboard
from src.gui.components.toolbar import StudioToolbar
from src.gui.styles import Theme, configure_styles
from src.utils.logger import get_gui_log_queue, get_logger

logger = get_logger("gui.app")


def resolve_asset_path(relative_path: str) -> Path:
    """Resolve asset paths in both source checkout and PyInstaller frozen bundles."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base = Path(sys._MEIPASS)  # type: ignore[attr-defined]
    else:
        base = Path(__file__).resolve().parent.parent.parent
    return base / relative_path


class ResumeAtsMatcherApp(tk.Tk):
    """High-DPI Windows ATS Resume Optimization Studio."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Resume & Keyword ATS Matcher Utility — Offline Studio")
        self.geometry("1420x880")
        self.minsize(1120, 700)

        self._apply_window_icon()
        configure_styles(self)

        self.status_var = tk.StringVar(
            value="Ready. Load a Resume and Job Description, or click 'Load Demo Resume & JD'."
        )

        self._build_shell()
        self._poll_log_queue()

    def _apply_window_icon(self) -> None:
        ico_path = resolve_asset_path("assets/app_icon.ico")
        if ico_path.exists():
            try:
                self.iconbitmap(default=str(ico_path))
            except tk.TclError:
                logger.debug("Could not apply iconbitmap from %s", ico_path)

    def _build_shell(self) -> None:
        self.toolbar = StudioToolbar(
            self,
            on_load_resume=self.on_load_resume,
            on_load_jd=self.on_load_jd,
            on_load_demo=self.on_load_demo,
            on_run_scan=self.on_run_scan,
            on_compare_variants=self.on_compare_variants,
            on_export_csv=self.on_export_csv,
            on_export_md=self.on_export_md,
        )
        self.toolbar.pack(side=tk.TOP, fill=tk.X)

        tk.Frame(self, height=1, bg=Theme.BORDER).pack(side=tk.TOP, fill=tk.X)

        self.dashboard = ScoreDashboard(self)
        self.dashboard.pack(side=tk.TOP, fill=tk.X)

        self.workspace_container = ttk.Frame(self, style="TFrame", padding=(12, 0, 12, 8))
        self.workspace_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Status bar
        status_bar = tk.Frame(self, bg=Theme.BG_PANEL, height=26)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        tk.Frame(status_bar, height=1, bg=Theme.BORDER).pack(side=tk.TOP, fill=tk.X)
        tk.Label(
            status_bar,
            textvariable=self.status_var,
            bg=Theme.BG_PANEL,
            fg=Theme.TEXT_MUTED,
            font=Theme.FONT_SMALL,
            anchor="w",
            padx=12,
            pady=4,
        ).pack(side=tk.LEFT, fill=tk.X, expand=True)

    def _poll_log_queue(self) -> None:
        log_q = get_gui_log_queue()
        try:
            while True:
                msg = log_q.get_nowait()
                self.status_var.set(msg)
        except queue.Empty:
            pass
        self.after(250, self._poll_log_queue)

    def on_load_resume(self) -> None:
        self.status_var.set("Load Resume action triggered.")

    def on_load_jd(self) -> None:
        self.status_var.set("Load Job Description action triggered.")

    def on_load_demo(self) -> None:
        self.status_var.set("Load Demo Resume & JD action triggered.")

    def on_run_scan(self) -> None:
        self.status_var.set("Run ATS Scan action triggered.")

    def on_compare_variants(self) -> None:
        self.status_var.set("Compare Resume Variants action triggered.")

    def on_export_csv(self) -> None:
        self.status_var.set("Export Keyword CSV action triggered.")

    def on_export_md(self) -> None:
        self.status_var.set("Export Action Plan (.md) action triggered.")
