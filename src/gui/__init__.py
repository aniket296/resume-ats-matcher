"""Native Windows Tkinter/TTK GUI package."""

from src.gui.app import ResumeAtsMatcherApp, VariantComparatorDialog
from src.gui.styles import Theme, configure_styles

__all__ = [
    "ResumeAtsMatcherApp",
    "Theme",
    "VariantComparatorDialog",
    "configure_styles",
]
