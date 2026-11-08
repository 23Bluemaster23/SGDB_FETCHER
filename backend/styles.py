from gi.repository import Gdk, Gtk


def load_css():
    css_provider:Gtk.CssProvider = Gtk.CssProvider()
    css_provider.load_from_path('resources/styles/styles.css')
    Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_USER
        )
