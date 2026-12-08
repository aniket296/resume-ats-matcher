"""Application entry point with Windows High-DPI awareness."""

from __future__ import annotations

import ctypes
import sys

from src.gui.app import ResumeAtsMatcherApp
from src.utils.logger import get_logger

logger = get_logger("main")


def enable_windows_dpi_awareness() -> None:
    """Enable per-monitor/system DPI awareness on Windows 10/11 for crisp rendering."""
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def main() -> None:
    enable_windows_dpi_awareness()
    logger.info("Launching Resume & Keyword ATS Matcher Studio")
    app = ResumeAtsMatcherApp()
    app.mainloop()


if __name__ == "__main__":
    main()
