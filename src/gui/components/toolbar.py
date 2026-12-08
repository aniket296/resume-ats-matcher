"""Top studio action toolbar with grouped Documents, Analysis, and Export controls."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable

from src.gui.styles import Theme


class StudioToolbar(ttk.Frame):
    """Grouped studio toolbar for loading documents, running scans, comparing, and exporting."""

    def __init__(
        self,
        parent: tk.Misc,
        on_load_resume: Callable[[], None],
        on_load_jd: Callable[[], None],
        on_load_demo: Callable[[], None],
        on_run_scan: Callable[[], None],
        on_compare_variants: Callable[[], None],
        on_export_csv: Callable[[], None],
        on_export_md: Callable[[], None],
    ) -> None:
        super().__init__(parent, style="Panel.TFrame", padding=(12, 8))

        # Brand badge on left
        brand_frame = ttk.Frame(self, style="Panel.TFrame")
        brand_frame.pack(side=tk.LEFT, padx=(0, 14))
        ttk.Label(
            brand_frame,
            text="ATS STUDIO",
            background=Theme.BG_PANEL,
            foreground=Theme.ACCENT_TEAL,
            font=(Theme.FONT_FAMILY, 11, "bold"),
        ).pack(anchor=tk.W)
        ttk.Label(
            brand_frame,
            text="100% Offline Matcher",
            style="PanelMuted.TLabel",
        ).pack(anchor=tk.W)

        self._add_divider()

        # Group 1: Documents
        docs_group = self._make_group("DOCUMENTS")
        ttk.Button(
            docs_group,
            text="📄 Load Resume (PDF/DOCX/TXT)",
            style="Toolbar.TButton",
            command=on_load_resume,
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            docs_group,
            text="📋 Load Job Description",
            style="Toolbar.TButton",
            command=on_load_jd,
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            docs_group,
            text="✨ Load Demo Resume & JD",
            style="Toolbar.TButton",
            command=on_load_demo,
        ).pack(side=tk.LEFT)

        self._add_divider()

        # Group 2: Analysis
        analysis_group = self._make_group("ANALYSIS")
        ttk.Button(
            analysis_group,
            text="⚡ Run ATS Scan",
            style="Accent.TButton",
            command=on_run_scan,
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            analysis_group,
            text="⚖️ Compare Resume Variants...",
            style="Toolbar.TButton",
            command=on_compare_variants,
        ).pack(side=tk.LEFT)

        self._add_divider()

        # Group 3: Export
        export_group = self._make_group("EXPORT")
        ttk.Button(
            export_group,
            text="📊 Export Keyword CSV",
            style="Toolbar.TButton",
            command=on_export_csv,
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            export_group,
            text="📝 Export Action Plan (.md)",
            style="Toolbar.TButton",
            command=on_export_md,
        ).pack(side=tk.LEFT)

    def _make_group(self, title: str) -> ttk.Frame:
        outer = ttk.Frame(self, style="Panel.TFrame")
        outer.pack(side=tk.LEFT, padx=4)
        ttk.Label(
            outer,
            text=title,
            background=Theme.BG_PANEL,
            foreground=Theme.TEXT_DIM,
            font=(Theme.FONT_FAMILY, 7, "bold"),
        ).pack(anchor=tk.W, pady=(0, 2))
        btn_row = ttk.Frame(outer, style="Panel.TFrame")
        btn_row.pack(anchor=tk.W)
        return btn_row

    def _add_divider(self) -> None:
        sep = tk.Frame(self, width=1, bg=Theme.BORDER)
        sep.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=2)
