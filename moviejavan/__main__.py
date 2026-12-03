"""Console entry point: ``python3 -m moviejavan`` or the ``moviejavan`` script."""

from __future__ import annotations

import sys

from . import __version__


def run() -> int:
    if len(sys.argv) == 2 and sys.argv[1] in ("--version", "-V"):
        print(f"moviejavan {__version__}")
        return 0
    if len(sys.argv) == 2 and sys.argv[1] in ("--help", "-h"):
        print(
            "moviejavan - native Linux shell for the MovieJavan web application\n"
            "\n"
            "Usage: moviejavan\n"
            "\n"
            "The real /playstore web app is rendered in WebKitGTK. Login is kept\n"
            "in a local WebKit profile; type=vlc links open VLC and type=idm\n"
            "links download to ~/Downloads/MovieJavan.\n"
        )
        return 0
    from .app import main

    return main()


if __name__ == "__main__":
    raise SystemExit(run())
