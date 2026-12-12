from gi.repository import Gtk


# Create a reusable dialog
def create_alert_dialog(parent: Gtk.Window, title: str, message: str):
    dialog: Gtk.AlertDialog = Gtk.AlertDialog(
        message=title, detail=message, default_button=0
    )
    dialog.show(parent)
