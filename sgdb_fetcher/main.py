import gi

gi.require_version(namespace="Gtk", version="4.0")
gi.require_version(namespace="Gdk", version="4.0")
import sys

from .backend.styles import load_css
from .frontend.application import Application

def run() -> None:
    load_css()
    app = Application()
    _ = app.run(sys.argv)

if __name__ == '__main__':
    run()
    