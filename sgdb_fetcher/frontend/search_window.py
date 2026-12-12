from collections.abc import Callable

from gi.repository import Gtk

from ..backend.sgdb import search_game
from ..backend.sqlite import set_game_data
from ..configuration.constants import SGDB_TOKEN_ERROR_MSG
from ..frontend.dialogs import create_alert_dialog

type OnCloseCallback = Callable[[], None]


class SearchWindow(Gtk.Window):
    def __init__(self, id: str, name: str, **kargs) -> None:
        super().__init__(
            **kargs,
            title="Edit Window",
            modal=True,
            width_request=500,
            height_request=400,
        )
        # VARIABLES
        self.id: str = id
        # MAIN BOX
        main_box: Gtk.Box = Gtk.Box(orientation="vertical", spacing=5, hexpand=True)
        self.set_child(child=main_box)
        # TOOLBOX
        tool_box: Gtk.Box = Gtk.Box(orientation="horizontal", spacing=2, hexpand=True)
        main_box.append(child=tool_box)
        self.name_entry: Gtk.Entry = Gtk.Entry(hexpand=True)
        self.name_entry.set_text(text=name)
        tool_box.append(child=self.name_entry)
        search_button: Gtk.Button = Gtk.Button(label="Search")
        _ = search_button.connect("clicked", self.get_search_results)
        tool_box.append(child=search_button)
        # Scrolled Window and name_box
        scrolled: Gtk.ScrolledWindow = Gtk.ScrolledWindow(hexpand=True, vexpand=True)
        scrolled.set_policy(
            hscrollbar_policy=Gtk.PolicyType.NEVER,
            vscrollbar_policy=Gtk.PolicyType.AUTOMATIC,
        )
        self.name_box: Gtk.Box = Gtk.Box(orientation="vertical", spacing=10)
        scrolled.set_child(child=self.name_box)
        main_box.append(child=scrolled)

    # Find the game ID using the text entered in the input field.
    def get_search_results(self, _btn: Gtk.Button) -> None:
        search_request: dict[str, str] | ValueError = search_game(
            term=self.name_entry.get_text()
        )
        if isinstance(search_request, ValueError):
            create_alert_dialog(
                parent=self, title="Error", message=SGDB_TOKEN_ERROR_MSG
            )
            return

        self.update_name_box(data=search_request["data"])

    # Update the namebox with the search result
    def update_name_box(self, data: dict[str, str]) -> None:
        child: Gtk.Widget | None = self.name_box.get_first_child()
        while child is not None:
            self.name_box.remove(child)
            child: Gtk.Widget | None = self.name_box.get_first_child()
        for game in data:
            game_name: GameName = GameName(
                name=game["name"],
                id_sgdb=game["id"],
                id_game=self.id,
                close_callback=self.close_window,
            )
            self.name_box.append(child=game_name)

    def close_window(self) -> None:
        self.close()

# The widget where the search results appear
class GameName(Gtk.Box):
    def __init__(
        self, name: str, id_sgdb: str, id_game: str, close_callback: OnCloseCallback
    ) -> None:
        super().__init__(orientation="horizontal")
        # VARIABLES
        self.close_callback: OnCloseCallback = close_callback
        self.id_game: str = id_game

        # BOX
        name_box: Gtk.Box = Gtk.Box(orientation="vertical", hexpand=True)
        self.append(child=name_box)
        # LABEL
        name_label: Gtk.Label = Gtk.Label(label=name)
        name_box.append(child=name_label)
        self.id_label: Gtk.Label = Gtk.Label(label=str(id_sgdb))
        name_box.append(child=self.id_label)
        # BUTTON
        select_button: Gtk.Button = Gtk.Button(label="Select")
        _ = select_button.connect("clicked", self.update_sgdb_id)
        self.append(child=select_button)

    # Update the database with the selected ID
    def update_sgdb_id(self, _btn: Gtk.Button | None = None) -> None:
        set_game_data(
            id=int(self.id_game), key="sgdb_id", value=self.id_label.get_label()
        )
        self.close_callback()
