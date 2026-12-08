"""Filterable Keyword Gap Matrix Treeview with JD Context & Tailoring Tip Inspector."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from src.gui.styles import Theme
from src.models.ats_models import KeywordMatch, MatchStatus, SkillCategory

_STATUS_BADGE = {
    MatchStatus.MISSING: "❌ MISSING",
    MatchStatus.PARTIAL: "⚠️ PARTIAL",
    MatchStatus.MATCHED: "✅ MATCHED",
}


class KeywordMatrixComponent(tk.Frame):
    """Filterable keyword table and live JD context + recommendation inspector card."""

    def __init__(self, parent: tk.Misc) -> None:
        super().__init__(
            parent,
            bg=Theme.BG_PANEL,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
        )
        self._all_matches: list[KeywordMatch] = []
        self._row_map: dict[str, KeywordMatch] = {}

        # Header
        header = tk.Frame(self, bg=Theme.BG_PANEL, padx=10, pady=8)
        header.pack(fill=tk.X)
        tk.Label(
            header,
            text="Keyword Gap Matrix",
            bg=Theme.BG_PANEL,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.FONT_SUBTITLE,
        ).pack(side=tk.LEFT)
        self.count_label = tk.Label(
            header,
            text="0 keywords",
            bg=Theme.BG_PANEL,
            fg=Theme.TEXT_DIM,
            font=Theme.FONT_SMALL,
        )
        self.count_label.pack(side=tk.RIGHT)

        # Filter bar
        filter_bar = tk.Frame(self, bg=Theme.BG_PANEL, padx=10, pady=4)
        filter_bar.pack(fill=tk.X)

        tk.Label(
            filter_bar,
            text="Status:",
            bg=Theme.BG_PANEL,
            fg=Theme.TEXT_MUTED,
            font=Theme.FONT_SMALL,
        ).pack(side=tk.LEFT, padx=(0, 4))

        self.status_var = tk.StringVar(value="All")
        self.status_combo = ttk.Combobox(
            filter_bar,
            textvariable=self.status_var,
            state="readonly",
            width=10,
            values=["All", "MISSING", "PARTIAL", "MATCHED"],
        )
        self.status_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.status_combo.bind("<<ComboboxSelected>>", lambda _e: self.apply_filters())

        tk.Label(
            filter_bar,
            text="Category:",
            bg=Theme.BG_PANEL,
            fg=Theme.TEXT_MUTED,
            font=Theme.FONT_SMALL,
        ).pack(side=tk.LEFT, padx=(0, 4))

        self.category_var = tk.StringVar(value="All")
        self.category_combo = ttk.Combobox(
            filter_bar,
            textvariable=self.category_var,
            state="readonly",
            width=15,
            values=[
                "All",
                SkillCategory.HARD_SKILL.value,
                SkillCategory.TOOL_PLATFORM.value,
                SkillCategory.CERTIFICATION.value,
                SkillCategory.SOFT_SKILL.value,
                SkillCategory.DOMAIN_TERM.value,
            ],
        )
        self.category_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.category_combo.bind("<<ComboboxSelected>>", lambda _e: self.apply_filters())

        tk.Label(
            filter_bar,
            text="Search:",
            bg=Theme.BG_PANEL,
            fg=Theme.TEXT_MUTED,
            font=Theme.FONT_SMALL,
        ).pack(side=tk.LEFT, padx=(0, 4))

        self.search_var = tk.StringVar(value="")
        self.search_entry = ttk.Entry(filter_bar, textvariable=self.search_var)
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.search_var.trace_add("write", lambda *_args: self.apply_filters())

        # Treeview container
        tree_frame = tk.Frame(self, bg=Theme.BG_PANEL, padx=10, pady=6)
        tree_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("keyword", "category", "status", "jd_freq", "resume_freq", "weight")
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
        )
        self.tree.heading("keyword", text="Keyword")
        self.tree.heading("category", text="Category")
        self.tree.heading("status", text="Status")
        self.tree.heading("jd_freq", text="JD Freq")
        self.tree.heading("resume_freq", text="Resume Freq")
        self.tree.heading("weight", text="Weight")

        self.tree.column("keyword", width=155, anchor=tk.W)
        self.tree.column("category", width=115, anchor=tk.W)
        self.tree.column("status", width=105, anchor=tk.CENTER)
        self.tree.column("jd_freq", width=65, anchor=tk.CENTER)
        self.tree.column("resume_freq", width=85, anchor=tk.CENTER)
        self.tree.column("weight", width=60, anchor=tk.CENTER)

        self.tree.tag_configure("MISSING", foreground=Theme.TAG_MISSING_FG)
        self.tree.tag_configure("PARTIAL", foreground=Theme.TAG_PARTIAL_FG)
        self.tree.tag_configure("MATCHED", foreground=Theme.TAG_MATCH_FG)

        vsb = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.bind("<<TreeviewSelect>>", self._on_row_selected)

        # Bottom JD Context & Tailoring Tip Card
        tk.Frame(self, height=1, bg=Theme.BORDER).pack(fill=tk.X)
        tip_card = tk.Frame(self, bg=Theme.BG_ELEVATED, padx=12, pady=10)
        tip_card.pack(fill=tk.X)

        self.tip_title = tk.Label(
            tip_card,
            text="JD Context & Tailoring Tip",
            bg=Theme.BG_ELEVATED,
            fg=Theme.ACCENT_TEAL,
            font=Theme.FONT_BODY_BOLD,
            anchor="w",
        )
        self.tip_title.pack(fill=tk.X)

        self.context_label = tk.Label(
            tip_card,
            text="Select any keyword row above to inspect its exact Job Description context sentence.",
            bg=Theme.BG_ELEVATED,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.FONT_BODY,
            justify=tk.LEFT,
            anchor="w",
            wraplength=520,
        )
        self.context_label.pack(fill=tk.X, pady=(4, 4))

        self.recommendation_label = tk.Label(
            tip_card,
            text="",
            bg=Theme.BG_ELEVATED,
            fg=Theme.TEXT_MUTED,
            font=Theme.FONT_SMALL,
            justify=tk.LEFT,
            anchor="w",
            wraplength=520,
        )
        self.recommendation_label.pack(fill=tk.X)

        tip_card.bind(
            "<Configure>",
            lambda e: self._update_wraplength(max(260, e.width - 28)),
        )

    def _update_wraplength(self, width: int) -> None:
        self.context_label.configure(wraplength=width)
        self.recommendation_label.configure(wraplength=width)

    def set_matches(self, matches: list[KeywordMatch]) -> None:
        """Load a fresh list of KeywordMatch records and refresh the table."""
        self._all_matches = list(matches)
        self.apply_filters()

    def apply_filters(self) -> None:
        """Filter displayed rows by status, category, and search query."""
        status_filter = self.status_var.get()
        cat_filter = self.category_var.get()
        query = self.search_var.get().strip().lower()

        self.tree.delete(*self.tree.get_children())
        self._row_map.clear()

        filtered: list[KeywordMatch] = []
        for kw in self._all_matches:
            if status_filter != "All" and kw.status.value != status_filter:
                continue
            if cat_filter != "All" and kw.category.value != cat_filter:
                continue
            if query and query not in kw.keyword.lower() and query not in kw.category.value.lower():
                continue
            filtered.append(kw)

        for idx, kw in enumerate(filtered):
            iid = f"kw_{idx}"
            self._row_map[iid] = kw
            self.tree.insert(
                "",
                tk.END,
                iid=iid,
                values=(
                    kw.keyword,
                    kw.category.value,
                    _STATUS_BADGE[kw.status],
                    kw.jd_count,
                    kw.resume_count,
                    f"{kw.weight:.1f}",
                ),
                tags=(kw.status.value,),
            )

        self.count_label.configure(
            text=f"Showing {len(filtered)} of {len(self._all_matches)} keywords"
        )

        # Auto-select first row so context card is immediately informative
        children = self.tree.get_children()
        if children:
            self.tree.selection_set(children[0])
            self._display_match_details(self._row_map[children[0]])
        else:
            self.tip_title.configure(text="JD Context & Tailoring Tip")
            self.context_label.configure(text="No keywords match the active filter.")
            self.recommendation_label.configure(text="")

    def _on_row_selected(self, _event: tk.Event) -> None:  # type: ignore[type-arg]
        selected = self.tree.selection()
        if not selected:
            return
        kw = self._row_map.get(selected[0])
        if kw:
            self._display_match_details(kw)

    def _display_match_details(self, kw: KeywordMatch) -> None:
        badge = _STATUS_BADGE[kw.status]
        self.tip_title.configure(
            text=f"{kw.keyword}  •  {kw.category.value}  •  {badge}"
        )
        snippet = (
            f"JD Context: \"{kw.jd_context_snippet}\""
            if kw.jd_context_snippet
            else "JD Context: Referenced in job description."
        )
        self.context_label.configure(text=snippet)
        self.recommendation_label.configure(text=f"Tip: {kw.recommendation}")
