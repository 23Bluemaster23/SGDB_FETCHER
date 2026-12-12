from collections.abc import Callable
from sqlite3 import OperationalError

from gi.repository import Gtk

from sgdb_fetcher.configuration.constants import LUTRIS_DB_NOT_FOUND_MSG

from ..backend.configparser import check_config_file
from ..backend.image_manager import get_image
from ..backend.sqlite import get_games, update_game_database
from ..frontend.config_window import ConfigWindow
from ..frontend.dialogs import create_alert_dialog
from ..frontend.edit_window import EditWindow

type OnCloseCallback = Callable[[], None]


class MainWindow(Gtk.ApplicationWindow):
    def __init__(self, application: Gtk.Application) -> None:
        super().__init__(application=application, title="SGDB FETCHER")
        self.set_size_request(width=800, height=600)
        # MainBox Created
        main_box: Gtk.Box = Gtk.Box(orientation="vertical")
        self.set_child(child=main_box)

        # ToolBox Created
        tool_box: Gtk.Box = Gtk.Box(
            orientation="horizontal",
            halign=Gtk.Align.END,
            spacing=10,
            css_classes=["toolbox"],
        )
        main_box.append(child=tool_box)

        # ToolBox Buttons
        update_button: Gtk.Button = Gtk.Button(
            label="Update Database", css_classes=["toolbox"]
        )
        _ = update_button.connect("clicked", self.update_game_box)
        tool_box.append(child=update_button)
        option_button: Gtk.Button = Gtk.Button(label="Options", css_classes=["toolbox"])
        _ = option_button.connect("clicked", self.open_config_window)
        tool_box.append(child=option_button)

        # Scrolled Window and GameBox
        scrolled: Gtk.ScrolledWindow = Gtk.ScrolledWindow(hexpand=True, vexpand=True)
        scrolled.set_policy(
            hscrollbar_policy=Gtk.PolicyType.NEVER,
            vscrollbar_policy=Gtk.PolicyType.AUTOMATIC,
        )

        self.game_box: Gtk.Box = Gtk.Box(orientation="vertical", spacing=10)
        scrolled.set_child(child=self.game_box)
        main_box.append(child=scrolled)

        # check files location
        check_config_file()

        # update game box
        self.update_game_box()

    # Update the GameBox by importing new games
    def update_game_box(self, _btn=None) -> None:
        error: OperationalError | None = update_game_database()
        if error:
            create_alert_dialog(self, "Error", LUTRIS_DB_NOT_FOUND_MSG)
            return
        games: list[dict[str, str]] = get_games()

        child: Gtk.Widget | None = self.game_box.get_first_child()

        while child is not None:
            self.game_box.remove(child)
            child = self.game_box.get_first_child()

        for game in games:
            game_widget: Game = Game(data=game, callback=self.update_game_box)
            self.game_box.append(child=game_widget)

    # Open the options window
    def open_config_window(self, _btn):
        config_window: ConfigWindow = ConfigWindow()
        config_window.present()


class Game(Gtk.Box):
    def __init__(
        self,
        data: dict[str, str],
        callback: OnCloseCallback,
    ):
        super().__init__(orientation="horizontal", spacing=5, css_classes=["game-card"])
        self.callback: OnCloseCallback = callback
        self.id: str = data["id"]
        self.slug: str = data["slug"]

        # GAME IMAGE
        game_image: Gtk.Picture = Gtk.Picture(can_shrink=False).new_for_pixbuf(
            pixbuf=get_image(self.slug, type=2)
        )
        self.append(child=game_image)

        # GAME DATA
        game_data: Gtk.Box = Gtk.Box(orientation="vertical", hexpand=True, spacing=5)
        self.append(child=game_data)
        name_label: Gtk.Label = Gtk.Label(label=data["name"], halign="start")
        game_data.append(child=name_label)
        launcher_label: Gtk.Label = Gtk.Label(label=data["launcher"], halign="start")
        game_data.append(child=launcher_label)

        # EDIT BUTTON
        edit_button: Gtk.Button = Gtk.Button(label="Edit", css_classes=["game-card"])
        _ = edit_button.connect("clicked", self.open_edit_window)
        self.append(child=edit_button)

    # Open the editing window
    def open_edit_window(self, _btn: Gtk.Button) -> None:
        edit_window: EditWindow = EditWindow(self.id, self.slug)
        _ = edit_window.connect("close-request", self.callback)
        edit_window.present()
