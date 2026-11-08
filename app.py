import os

import gi



gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
import sys

from backend.styles import load_css
from frontend.application import Application
from pathlib import Path

APPDIR = os.environ.get("APPDIR")


if __name__ == '__main__':

    load_css()
    app = Application()
    app.run(sys.argv)
