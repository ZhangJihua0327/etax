#!/usr/bin/env python3
"""Cross-platform entrypoint for the small-taxpayer quarterly report.

Dispatches to the Windows implementation (win32com + openpyxl) on Windows and
to the macOS/Linux implementation (xlrd + xlwt + xlutils) elsewhere. Both
implementations expose the same CLI, so downstream commands do not need to
know which one they hit.
"""
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _target() -> Path:
    if sys.platform.startswith("win"):
        return HERE / "generate_small_taxpayer_q_report_win.py"
    return HERE / "generate_small_taxpayer_q_report_mac.py"


def main() -> None:
    target = _target()
    if not target.exists():
        raise SystemExit(f"missing platform script: {target}")
    runpy.run_path(str(target), run_name="__main__")


if __name__ == "__main__":
    main()
