from gi.repository import Gio, Gtk

from ..backend.configparser import get_config, save_config
from ..configuration.constants import CONFIG_TYPE


class ConfigWindow(Gtk.Window):
    def __init__(self, **kargs):
        super().__init__(**kargs)
        # The widgets for each option are stored here.
        self.config_widgets: dict = {}

        self.set_size_request(500, 500)
        self.set_modal(True)

        # Main Box
        main_box: Gtk.Box = Gtk.Box(orientation="vertical")
        self.set_child(main_box)

        # Config Box
        self.config_box: Gtk.Box = Gtk.Box(
            orientation="vertical", spacing=5, vexpand=True
        )
        main_box.append(self.config_box)

        # The options widgets are created.
        self.create_config_widgets()

        # Action buttons (OK, Apply, Cancel) are created.
        action_box: Gtk.Box = Gtk.Box(orientation="horizontal", spacing=3, halign="end")
        main_box.append(action_box)

        accept_button: Gtk.Button = Gtk.Button(label="Accept")
        accept_button.connect("clicked", self.accept_btn_action)
        action_box.append(accept_button)

        self.apply_button: Gtk.Button = Gtk.Button(label="Apply", sensitive=False)
        self.apply_button.connect("clicked", self.apply_btn_action)
        action_box.append(self.apply_button)

        cancel_button: Gtk.Button = Gtk.Button(label="Cancel")
        action_box.append(cancel_button)

    # The widgets are created following the template.
    def create_config_widgets(self):

        for section, configs in CONFIG_TYPE.items():
            section_label: Gtk.Label = Gtk.Label(label=section)
            self.config_box.append(section_label)

            for config, type_data in configs.items():
                box: Gtk.Box = Gtk.Box(orientation="horizontal", spacing=3)
                self.config_box.append(box)

                config_label: Gtk.Label = Gtk.Label(label=config)
                box.append(config_label)

                widget: Gtk.Entry | FileBox

                if type_data[0] == "str":
                    widget = Gtk.Entry(hexpand=True, text=get_config(section, config))
                    widget.connect(
                        "changed", lambda _btn: self.apply_button.set_sensitive(True)
                    )
                    box.append(widget)
                elif type_data[0] in ["dir", "file"]:
                    widget = FileBox(type_data=type_data, parent=self)

                    widget.entry.set_text(get_config(section, config))

                    widget.entry.connect(
                        "changed", lambda _btn: self.apply_button.set_sensitive(True)
                    )
                    box.append(widget)

                self.config_widgets[section, config] = [widget, type]

    # Save settings
    def save_config(self):
        new_config: dict[str, dict] = {}

        for keys, widget in self.config_widgets.items():
            new_config.setdefault(keys[0], {})
            if type(widget[0]) == Gtk.Entry:
                new_config[keys[0]][keys[1]] = widget[0].get_text()
            elif type(widget[0]) == FileBox:
                new_config[keys[0]][keys[1]] = widget[0].entry.get_text()
        save_config(new_config)

    # Apply and accept events
    def apply_btn_action(self, _btn):
        self.save_config()
        self.apply_button.set_sensitive(False)

    def accept_btn_action(self, _btn):
        self.save_config()
        self.close()

# File settings widget
class FileBox(Gtk.Box):
    def __init__(self, type_data: list, parent: Gtk.Window, **kargs):
        super().__init__(orientation="horizontal", hexpand=True, spacing=5)
        self.type_data: list = type_data
        self.parent: Gtk.Window = parent
        self.entry: Gtk.Entry = Gtk.Entry(hexpand=True)
        self.append(self.entry)
        self.button: Gtk.Button = Gtk.Button(label="Set")
        self.button.connect("clicked", self.open_dialog)
        self.append(self.button)

    def open_dialog(self, _btn):
        dialog: Gtk.FileDialog = Gtk.FileDialog()

        def _on_dir_dialog_finish(dialog: Gtk.FileDialog, result: Gio.AsyncResult):
            try:
                file: Gio.File = dialog.select_folder_finish(result)
                if file is not None:
                    self.entry.set_text(file.get_path() + "/")
            except Exception as e:
                print(e)

        def _on_file_dialog_finish(dialog: Gtk.FileDialog, result: Gio.AsyncResult):
            try:
                file: Gio.File = dialog.open_finish(result)
                if file is not None:
                    self.entry.set_text(file.get_path())
            except Exception as e:
                print(e)

        if self.type_data[0] == "dir":
            dialog.select_folder(self.parent, callback=_on_dir_dialog_finish)
        elif self.type_data[0] == "file":
            filter: Gtk.FileFilter = Gtk.FileFilter()
            filter.set_name(self.type_data[2])
            filter.add_pattern(self.type_data[1])

            filter_list: Gio.ListStore = Gio.ListStore()
            filter_list.append(filter)

            dialog.set_filters(filter_list)
            dialog.set_default_filter(filter)

            dialog.open(self.parent, callback=_on_file_dialog_finish)
