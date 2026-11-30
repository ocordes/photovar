#!/usr/bin/env python3
"""photovar - main program.

Started through ./bin/photovar, which prepares .venv/ and runs src/starter.py;
the starter verifies requirements.txt and then calls ``main()`` here. This module
must not check requirements or call ``sys.exit()`` itself.
"""

from __future__ import annotations

import sys

from PyQt6.QtWidgets import QApplication

from window import MainWindow

__version__ = "0.1.0"


def main(argv: list[str] | None = None) -> int:
    app = QApplication([sys.argv[0], *(argv or [])])
    app.setApplicationName("photovar")
    app.setApplicationDisplayName("photovar")

    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
