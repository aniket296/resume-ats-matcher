"""2-tab Structural ATS Formatting Checklist and Keyword-Highlighted Text Inspector."""

from __future__ import annotations

import re
import tkinter as tk
from tkinter import ttk

from src.gui.styles import Theme
from src.models.ats_models import KeywordMatch, MatchStatus, StructuralCheck
from src.utils.taxonomy import get_aliases_for_canonical


def _term_pattern(term: str) -> re.Pattern[str]:
    escaped = re.escape(term)
    escaped = re.sub(r"\\ ", r"\\s+", escaped)
    prefix = r"(?<![A-Za-z0-9_])" if term[0].isalnum() else r"(?<!\S)"
    suffix = r"(?![A-Za-z0-9_])"
    return re.compile(f"{prefix}{escaped}{suffix}", re.IGNORECASE)


class AuditPreviewComponent(tk.Frame):
    """Right-side 2-tab inspector: Structural ATS Audit + Highlighted JD & Resume."""

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(
            parent,
            bg=Theme.BG_PANEL,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
        )

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        # Tab 1: Structural ATS Audit
        self.audit_tab = tk.Frame(self.notebook, bg=Theme.BG_PANEL)
        self.notebook.add(self.audit_tab, text="🛡️ Structural ATS Audit")
        self._build_audit_tab()

        # Tab 2: Highlighted JD & Resume
        self.highlight_tab = tk.Frame(self.notebook, bg=Theme.BG_PANEL)
        self.notebook.add(self.highlight_tab, text="🔍 Highlighted JD & Resume")
        self._build_highlight_tab()

    def _build_audit_tab(self) -> None:
        summary_bar = tk.Frame(self.audit_tab, bg=Theme.BG_ELEVATED, padx=10, pady=8)
        summary_bar.pack(fill=tk.X, pady=(4, 6))

        self.audit_summary_label = tk.Label(
            summary_bar,
            text="Run an ATS Scan to evaluate 7 structural formatting checks.",
            bg=Theme.BG_ELEVATED,
            fg=Theme.TEXT_MUTED,
            font=Theme.FONT_BODY_BOLD,
            anchor="w",
        )
        self.audit_summary_label.pack(fill=tk.X)

        # Scrollable checklist canvas
        container = tk.Frame(self.audit_tab, bg=Theme.BG_PANEL)
        container.pack(fill=tk.BOTH, expand=True)

        self.audit_canvas = tk.Canvas(
            container,
            bg=Theme.BG_PANEL,
            highlightthickness=0,
        )
        vsb = ttk.Scrollbar(container, orient=tk.VERTICAL, command=self.audit_canvas.yview)
        self.audit_canvas.configure(yscrollcommand=vsb.set)

        self.checks_inner = tk.Frame(self.audit_canvas, bg=Theme.BG_PANEL)
        self._canvas_win = self.audit_canvas.create_window(
            (0, 0), window=self.checks_inner, anchor="nw"
        )

        self.checks_inner.bind(
            "<Configure>",
            lambda _e: self.audit_canvas.configure(
                scrollregion=self.audit_canvas.bbox("all")
            ),
        )
        self.audit_canvas.bind(
            "<Configure>",
            lambda e: self.audit_canvas.itemconfigure(self._canvas_win, width=e.width),
        )

        self.audit_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

    def _build_highlight_tab(self) -> None:
        # Legend bar
        legend = tk.Frame(self.highlight_tab, bg=Theme.BG_ELEVATED, padx=10, pady=6)
        legend.pack(fill=tk.X, pady=(4, 6))

        tk.Label(
            legend,
            text="Highlights:",
            bg=Theme.BG_ELEVATED,
            fg=Theme.TEXT_MUTED,
            font=Theme.FONT_SMALL,
        ).pack(side=tk.LEFT, padx=(0, 8))

        for label_text, bg_c, fg_c in (
            ("Matched Keyword", Theme.TAG_MATCH_BG, Theme.TAG_MATCH_FG),
            ("Partial Match", Theme.TAG_PARTIAL_BG, Theme.TAG_PARTIAL_FG),
            ("Missing JD Keyword", Theme.TAG_MISSING_BG, Theme.TAG_MISSING_FG),
        ):
            tk.Label(
                legend,
                text=f" {label_text} ",
                bg=bg_c,
                fg=fg_c,
                font=Theme.FONT_SMALL,
                padx=4,
                pady=1,
            ).pack(side=tk.LEFT, padx=(0, 8))

        # Side-by-side read-only text viewers
        split = ttk.PanedWindow(self.highlight_tab, orient=tk.HORIZONTAL)
        split.pack(fill=tk.BOTH, expand=True)

        self.jd_viewer = self._make_readonly_viewer(split, "Job Description (ATS View)")
        self.resume_viewer = self._make_readonly_viewer(split, "Resume (ATS View)")

    def _make_readonly_viewer(self, parent: ttk.PanedWindow, title: str) -> tk.Text:
        frame = tk.Frame(parent, bg=Theme.BG_PANEL)
        parent.add(frame, weight=1)

        tk.Label(
            frame,
            text=title,
            bg=Theme.BG_PANEL,
            fg=Theme.ACCENT_TEAL,
            font=Theme.FONT_BODY_BOLD,
            anchor="w",
            padx=6,
            pady=4,
        ).pack(fill=tk.X)

        text_wrap = tk.Frame(frame, bg=Theme.BG_INPUT)
        text_wrap.pack(fill=tk.BOTH, expand=True, padx=4, pady=(0, 4))

        txt = tk.Text(
            text_wrap,
            bg=Theme.BG_INPUT,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.FONT_CODE,
            wrap=tk.WORD,
            relief="flat",
            padx=8,
            pady=8,
            state=tk.DISABLED,
        )
        vsb = ttk.Scrollbar(text_wrap, orient=tk.VERTICAL, command=txt.yview)
        txt.configure(yscrollcommand=vsb.set)
        txt.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        txt.tag_configure(
            "MATCHED",
            background=Theme.TAG_MATCH_BG,
            foreground=Theme.TAG_MATCH_FG,
            font=(Theme.FONT_MONO, 9, "bold"),
        )
        txt.tag_configure(
            "PARTIAL",
            background=Theme.TAG_PARTIAL_BG,
            foreground=Theme.TAG_PARTIAL_FG,
            font=(Theme.FONT_MONO, 9, "bold"),
        )
        txt.tag_configure(
            "MISSING",
            background=Theme.TAG_MISSING_BG,
            foreground=Theme.TAG_MISSING_FG,
            font=(Theme.FONT_MONO, 9, "bold"),
        )
        return txt

    def update_audit(self, checks: list[StructuralCheck]) -> None:
        """Render the structural ATS checks list."""
        for child in self.checks_inner.winfo_children():
            child.destroy()

        passed_cnt = sum(1 for c in checks if c.passed)
        total = len(checks)
        summary_fg = (
            Theme.ACCENT_EMERALD
            if passed_cnt == total and total > 0
            else (Theme.ACCENT_AMBER if passed_cnt >= 5 else Theme.ACCENT_CORAL)
        )
        self.audit_summary_label.configure(
            text=f"Structural Readiness: {passed_cnt} / {total} Checks Passed",
            fg=summary_fg,
        )

        for chk in checks:
            card = tk.Frame(
                self.checks_inner,
                bg=Theme.BG_INPUT,
                highlightbackground=Theme.BORDER,
                highlightthickness=1,
                padx=10,
                pady=8,
            )
            card.pack(fill=tk.X, padx=4, pady=4)

            top_row = tk.Frame(card, bg=Theme.BG_INPUT)
            top_row.pack(fill=tk.X)

            if chk.passed:
                status_txt = "✅ PASS"
                status_fg = Theme.ACCENT_EMERALD
                status_bg = Theme.TAG_MATCH_BG
            elif chk.severity == "HIGH":
                status_txt = "❌ FAIL"
                status_fg = Theme.ACCENT_CORAL
                status_bg = Theme.TAG_MISSING_BG
            else:
                status_txt = "⚠️ WARN"
                status_fg = Theme.ACCENT_AMBER
                status_bg = Theme.TAG_PARTIAL_BG

            tk.Label(
                top_row,
                text=status_txt,
                bg=status_bg,
                fg=status_fg,
                font=(Theme.FONT_FAMILY, 8, "bold"),
                padx=6,
                pady=1,
            ).pack(side=tk.LEFT, padx=(0, 8))

            tk.Label(
                top_row,
                text=chk.title,
                bg=Theme.BG_INPUT,
                fg=Theme.TEXT_PRIMARY,
                font=Theme.FONT_BODY_BOLD,
            ).pack(side=tk.LEFT)

            sev_fg = (
                Theme.ACCENT_CORAL
                if chk.severity == "HIGH"
                else (Theme.ACCENT_AMBER if chk.severity == "MEDIUM" else Theme.TEXT_DIM)
            )
            tk.Label(
                top_row,
                text=chk.severity,
                bg=Theme.BG_ELEVATED,
                fg=sev_fg,
                font=(Theme.FONT_FAMILY, 7, "bold"),
                padx=6,
                pady=1,
            ).pack(side=tk.RIGHT)

            tk.Label(
                card,
                text=chk.details,
                bg=Theme.BG_INPUT,
                fg=Theme.TEXT_MUTED,
                font=Theme.FONT_SMALL,
                justify=tk.LEFT,
                anchor="w",
                wraplength=360,
            ).pack(fill=tk.X, pady=(5, 0))

    def update_highlights(
        self,
        jd_text: str,
        resume_text: str,
        matches: list[KeywordMatch],
    ) -> None:
        """Populate and color-tag matched, partial, and missing keywords in both viewers."""
        self._apply_text_highlights(self.jd_viewer, jd_text, matches, highlight_missing=True)
        self._apply_text_highlights(self.resume_viewer, resume_text, matches, highlight_missing=False)

    def _apply_text_highlights(
        self,
        widget: tk.Text,
        text: str,
        matches: list[KeywordMatch],
        highlight_missing: bool,
    ) -> None:
        widget.configure(state=tk.NORMAL)
        widget.delete("1.0", tk.END)
        widget.insert("1.0", text or "")

        for tag in ("MATCHED", "PARTIAL", "MISSING"):
            widget.tag_remove(tag, "1.0", tk.END)

        if text:
            for kw in matches:
                if kw.status == MatchStatus.MISSING and not highlight_missing:
                    continue
                tag = kw.status.value
                forms = set(get_aliases_for_canonical(kw.normalized_key))
                forms.add(kw.keyword)
                for form in sorted(forms, key=len, reverse=True):
                    if not form:
                        continue
                    pat = _term_pattern(form)
                    for m in pat.finditer(text):
                        start_idx = f"1.0 + {m.start()} chars"
                        end_idx = f"1.0 + {m.end()} chars"
                        widget.tag_add(tag, start_idx, end_idx)

        widget.configure(state=tk.DISABLED)
