"""Visual ATS Score Dashboard with custom Canvas circular ring gauge and 4 KPI cards."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from src.gui.styles import Theme, score_color
from src.models.ats_models import AtsAnalysisResult


class _KpiCard(tk.Frame):
    """Single breakdown KPI card with label, percentage, and horizontal bar."""

    def __init__(self, parent: tk.Misc, title: str, weight_label: str) -> None:
        super().__init__(
            parent,
            bg=Theme.BG_PANEL,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
            padx=12,
            pady=10,
        )

        header = tk.Frame(self, bg=Theme.BG_PANEL)
        header.pack(fill=tk.X)
        tk.Label(
            header,
            text=title,
            bg=Theme.BG_PANEL,
            fg=Theme.TEXT_MUTED,
            font=Theme.FONT_BODY_BOLD,
        ).pack(side=tk.LEFT)
        tk.Label(
            header,
            text=weight_label,
            bg=Theme.BG_PANEL,
            fg=Theme.TEXT_DIM,
            font=Theme.FONT_SMALL,
        ).pack(side=tk.RIGHT)

        self.value_label = tk.Label(
            self,
            text="--.-%",
            bg=Theme.BG_PANEL,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.FONT_KPI_VALUE,
            anchor="w",
        )
        self.value_label.pack(fill=tk.X, pady=(4, 6))

        self.bar_canvas = tk.Canvas(
            self,
            height=8,
            bg=Theme.BG_INPUT,
            highlightthickness=0,
        )
        self.bar_canvas.pack(fill=tk.X)
        self._current_score = 0.0
        self.bar_canvas.bind("<Configure>", lambda _e: self._draw_bar())

    def set_score(self, score: float) -> None:
        self._current_score = max(0.0, min(100.0, score))
        color = score_color(self._current_score)
        self.value_label.configure(text=f"{self._current_score:.1f}%", fg=color)
        self._draw_bar()

    def _draw_bar(self) -> None:
        self.bar_canvas.delete("all")
        w = max(1, self.bar_canvas.winfo_width())
        h = max(1, self.bar_canvas.winfo_height())
        self.bar_canvas.create_rectangle(0, 0, w, h, fill=Theme.BG_INPUT, outline="")
        fill_w = int(w * (self._current_score / 100.0))
        if fill_w > 0:
            self.bar_canvas.create_rectangle(
                0, 0, fill_w, h, fill=score_color(self._current_score), outline=""
            )


class ScoreDashboard(ttk.Frame):
    """Upper metrics panel with Circular ATS Match Score Ring and 4 breakdown KPI cards."""

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(parent, style="TFrame", padding=(12, 10))

        # Left: Circular Gauge Card
        gauge_card = tk.Frame(
            self,
            bg=Theme.BG_PANEL,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
            padx=14,
            pady=8,
        )
        gauge_card.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 12))

        self.ring_canvas = tk.Canvas(
            gauge_card,
            width=126,
            height=126,
            bg=Theme.BG_PANEL,
            highlightthickness=0,
        )
        self.ring_canvas.pack(side=tk.LEFT, padx=(0, 12))

        verdict_col = tk.Frame(gauge_card, bg=Theme.BG_PANEL)
        verdict_col.pack(side=tk.LEFT, fill=tk.Y, pady=8)

        tk.Label(
            verdict_col,
            text="OVERALL ATS MATCH",
            bg=Theme.BG_PANEL,
            fg=Theme.TEXT_DIM,
            font=(Theme.FONT_FAMILY, 8, "bold"),
        ).pack(anchor=tk.W)

        self.verdict_badge = tk.Label(
            verdict_col,
            text="READY TO SCAN",
            bg=Theme.BG_ELEVATED,
            fg=Theme.TEXT_MUTED,
            font=(Theme.FONT_FAMILY, 9, "bold"),
            padx=10,
            pady=4,
        )
        self.verdict_badge.pack(anchor=tk.W, pady=(6, 8))

        self.counts_label = tk.Label(
            verdict_col,
            text="Matched: 0  |  Missing: 0",
            bg=Theme.BG_PANEL,
            fg=Theme.TEXT_MUTED,
            font=Theme.FONT_SMALL,
        )
        self.counts_label.pack(anchor=tk.W)

        self.files_label = tk.Label(
            verdict_col,
            text="Load a Resume & JD or click Demo",
            bg=Theme.BG_PANEL,
            fg=Theme.TEXT_DIM,
            font=Theme.FONT_SMALL,
        )
        self.files_label.pack(anchor=tk.W, pady=(4, 0))

        # Right: 4 KPI Cards Grid
        kpi_grid = ttk.Frame(self, style="TFrame")
        kpi_grid.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        for col_idx in range(4):
            kpi_grid.columnconfigure(col_idx, weight=1, uniform="kpi")
        kpi_grid.rowconfigure(0, weight=1)

        self.card_hard = _KpiCard(kpi_grid, "Hard Skills", "45% wt")
        self.card_tools = _KpiCard(kpi_grid, "Tools & Certs", "25% wt")
        self.card_soft = _KpiCard(kpi_grid, "Soft Skills", "15% wt")
        self.card_semantic = _KpiCard(kpi_grid, "Semantic Fit", "15% wt")

        self.card_hard.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.card_tools.grid(row=0, column=1, sticky="nsew", padx=(0, 8))
        self.card_soft.grid(row=0, column=2, sticky="nsew", padx=(0, 8))
        self.card_semantic.grid(row=0, column=3, sticky="nsew")

        self._draw_ring(0.0, initialized=False)

    def _draw_ring(self, score: float, initialized: bool = True) -> None:
        c = self.ring_canvas
        c.delete("all")
        pad = 12
        size = 126
        x0, y0, x1, y1 = pad, pad, size - pad, size - pad

        # Background track ring
        c.create_oval(x0, y0, x1, y1, outline=Theme.BG_INPUT, width=11)

        if initialized:
            clamped = max(0.0, min(100.0, score))
            color = score_color(clamped)
            extent = -(clamped / 100.0) * 359.9
            if clamped > 0:
                c.create_arc(
                    x0,
                    y0,
                    x1,
                    y1,
                    start=90,
                    extent=extent,
                    style=tk.ARC,
                    outline=color,
                    width=11,
                )
            c.create_text(
                size / 2,
                size / 2 - 4,
                text=f"{clamped:.0f}%",
                fill=color,
                font=Theme.FONT_RING_VALUE,
            )
            c.create_text(
                size / 2,
                size / 2 + 18,
                text="ATS SCORE",
                fill=Theme.TEXT_DIM,
                font=(Theme.FONT_FAMILY, 7, "bold"),
            )
        else:
            c.create_text(
                size / 2,
                size / 2 - 4,
                text="--%",
                fill=Theme.TEXT_DIM,
                font=Theme.FONT_RING_VALUE,
            )
            c.create_text(
                size / 2,
                size / 2 + 18,
                text="ATS SCORE",
                fill=Theme.TEXT_DIM,
                font=(Theme.FONT_FAMILY, 7, "bold"),
            )

    def update_result(self, result: AtsAnalysisResult) -> None:
        """Render an AtsAnalysisResult onto the circular ring gauge and 4 KPI cards."""
        self._draw_ring(result.overall_score, initialized=True)
        color = score_color(result.overall_score)
        verdict = result.readiness_verdict

        if verdict == "STRONG MATCH":
            badge_bg = Theme.TAG_MATCH_BG
        elif verdict == "MODERATE MATCH":
            badge_bg = Theme.TAG_PARTIAL_BG
        else:
            badge_bg = Theme.TAG_MISSING_BG

        self.verdict_badge.configure(text=verdict, bg=badge_bg, fg=color)
        self.counts_label.configure(
            text=(
                f"Matched: {result.matched_count}  |  "
                f"Partial: {result.partial_count}  |  "
                f"Missing: {result.missing_count}"
            )
        )
        self.files_label.configure(
            text=f"{result.resume_name}  vs.  {result.jd_name}"
        )

        self.card_hard.set_score(result.hard_skill_score)
        self.card_tools.set_score(result.tool_cert_score)
        self.card_soft.set_score(result.soft_skill_score)
        self.card_semantic.set_score(result.semantic_similarity_score)
