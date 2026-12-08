"""Royal Plum-Slate & Coral-Teal studio color palette and TTK theme configuration."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk


class Theme:
    """Project-specific Royal Plum-Slate & Coral-Teal palette and typography."""

    BG_CANVAS = "#1E1B2E"
    BG_PANEL = "#2A2640"
    BG_ELEVATED = "#332E4D"
    BG_INPUT = "#171425"
    BORDER = "#3F3A5E"

    ACCENT_TEAL = "#14B8A6"
    ACCENT_TEAL_HOVER = "#0D9488"
    ACCENT_CORAL = "#F43F5E"
    ACCENT_AMBER = "#F59E0B"
    ACCENT_EMERALD = "#10B981"

    TEXT_PRIMARY = "#F8FAFC"
    TEXT_MUTED = "#CBD5E1"
    TEXT_DIM = "#94A3B8"
    TEXT_DARK = "#0F172A"

    # Subtle tinted backgrounds for highlighted text & badges
    TAG_MATCH_BG = "#123C36"
    TAG_MATCH_FG = "#34D399"
    TAG_PARTIAL_BG = "#423015"
    TAG_PARTIAL_FG = "#FBBF24"
    TAG_MISSING_BG = "#4A1828"
    TAG_MISSING_FG = "#FB7185"

    FONT_FAMILY = "Segoe UI"
    FONT_MONO = "Consolas"

    FONT_TITLE = (FONT_FAMILY, 13, "bold")
    FONT_SUBTITLE = (FONT_FAMILY, 10, "bold")
    FONT_BODY = (FONT_FAMILY, 9)
    FONT_BODY_BOLD = (FONT_FAMILY, 9, "bold")
    FONT_SMALL = (FONT_FAMILY, 8)
    FONT_KPI_VALUE = (FONT_FAMILY, 16, "bold")
    FONT_RING_VALUE = (FONT_FAMILY, 19, "bold")
    FONT_CODE = (FONT_MONO, 9)


def score_color(score: float) -> str:
    """Return dynamic semantic color for an ATS score [0, 100]."""
    if score >= 75.0:
        return Theme.ACCENT_EMERALD
    if score >= 50.0:
        return Theme.ACCENT_AMBER
    return Theme.ACCENT_CORAL


def configure_styles(root: tk.Tk) -> ttk.Style:
    """Apply the Royal Plum-Slate & Coral-Teal theme to the Tkinter/TTK root."""
    root.configure(bg=Theme.BG_CANVAS)
    style = ttk.Style(root)
    style.theme_use("clam")

    # Base widget defaults
    style.configure(
        ".",
        background=Theme.BG_CANVAS,
        foreground=Theme.TEXT_PRIMARY,
        font=Theme.FONT_BODY,
        bordercolor=Theme.BORDER,
        darkcolor=Theme.BG_CANVAS,
        lightcolor=Theme.BG_PANEL,
        troughcolor=Theme.BG_INPUT,
        focuscolor=Theme.ACCENT_TEAL,
    )

    style.configure("TFrame", background=Theme.BG_CANVAS)
    style.configure("Panel.TFrame", background=Theme.BG_PANEL)
    style.configure(
        "Card.TFrame",
        background=Theme.BG_PANEL,
        relief="solid",
        borderwidth=1,
    )

    style.configure("TLabel", background=Theme.BG_CANVAS, foreground=Theme.TEXT_PRIMARY)
    style.configure("Panel.TLabel", background=Theme.BG_PANEL, foreground=Theme.TEXT_PRIMARY)
    style.configure(
        "Muted.TLabel",
        background=Theme.BG_CANVAS,
        foreground=Theme.TEXT_MUTED,
        font=Theme.FONT_SMALL,
    )
    style.configure(
        "PanelMuted.TLabel",
        background=Theme.BG_PANEL,
        foreground=Theme.TEXT_MUTED,
        font=Theme.FONT_SMALL,
    )
    style.configure(
        "SectionTitle.TLabel",
        background=Theme.BG_PANEL,
        foreground=Theme.TEXT_PRIMARY,
        font=Theme.FONT_SUBTITLE,
    )

    # Primary Accent Button (Teal)
    style.configure(
        "Accent.TButton",
        background=Theme.ACCENT_TEAL,
        foreground=Theme.TEXT_DARK,
        font=Theme.FONT_BODY_BOLD,
        padding=(12, 6),
        borderwidth=0,
    )
    style.map(
        "Accent.TButton",
        background=[("active", Theme.ACCENT_TEAL_HOVER), ("pressed", Theme.ACCENT_TEAL_HOVER)],
        foreground=[("disabled", Theme.TEXT_DIM)],
    )

    # Secondary Toolbar Button
    style.configure(
        "Toolbar.TButton",
        background=Theme.BG_ELEVATED,
        foreground=Theme.TEXT_PRIMARY,
        font=Theme.FONT_BODY,
        padding=(10, 6),
        borderwidth=1,
        relief="flat",
    )
    style.map(
        "Toolbar.TButton",
        background=[("active", Theme.BORDER), ("pressed", Theme.BORDER)],
    )

    # Entry & Combobox
    style.configure(
        "TEntry",
        fieldbackground=Theme.BG_INPUT,
        foreground=Theme.TEXT_PRIMARY,
        insertcolor=Theme.TEXT_PRIMARY,
        bordercolor=Theme.BORDER,
        padding=(6, 4),
    )
    style.configure(
        "TCombobox",
        fieldbackground=Theme.BG_INPUT,
        background=Theme.BG_ELEVATED,
        foreground=Theme.TEXT_PRIMARY,
        arrowcolor=Theme.TEXT_PRIMARY,
        bordercolor=Theme.BORDER,
        padding=(5, 3),
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", Theme.BG_INPUT)],
        foreground=[("readonly", Theme.TEXT_PRIMARY)],
    )

    # Notebook & Tabs
    style.configure(
        "TNotebook",
        background=Theme.BG_PANEL,
        borderwidth=0,
        tabmargins=(4, 4, 4, 0),
    )
    style.configure(
        "TNotebook.Tab",
        background=Theme.BG_CANVAS,
        foreground=Theme.TEXT_MUTED,
        font=Theme.FONT_BODY_BOLD,
        padding=(12, 6),
        borderwidth=0,
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", Theme.BG_ELEVATED), ("active", Theme.BG_ELEVATED)],
        foreground=[("selected", Theme.ACCENT_TEAL), ("active", Theme.TEXT_PRIMARY)],
    )

    # Treeview
    style.configure(
        "Treeview",
        background=Theme.BG_INPUT,
        foreground=Theme.TEXT_PRIMARY,
        fieldbackground=Theme.BG_INPUT,
        rowheight=26,
        borderwidth=0,
        font=Theme.FONT_BODY,
    )
    style.configure(
        "Treeview.Heading",
        background=Theme.BG_ELEVATED,
        foreground=Theme.TEXT_PRIMARY,
        font=Theme.FONT_BODY_BOLD,
        borderwidth=0,
        padding=(6, 5),
    )
    style.map(
        "Treeview",
        background=[("selected", Theme.BORDER)],
        foreground=[("selected", Theme.TEXT_PRIMARY)],
    )
    style.map(
        "Treeview.Heading",
        background=[("active", Theme.BORDER)],
    )

    # PanedWindow & Scrollbar
    style.configure("TPanedwindow", background=Theme.BG_CANVAS)
    style.configure("Sash", sashthickness=5, background=Theme.BORDER)
    style.configure(
        "Vertical.TScrollbar",
        background=Theme.BG_ELEVATED,
        troughcolor=Theme.BG_CANVAS,
        bordercolor=Theme.BG_CANVAS,
        arrowcolor=Theme.TEXT_MUTED,
    )
    style.configure(
        "Horizontal.TScrollbar",
        background=Theme.BG_ELEVATED,
        troughcolor=Theme.BG_CANVAS,
        bordercolor=Theme.BG_CANVAS,
        arrowcolor=Theme.TEXT_MUTED,
    )

    return style
