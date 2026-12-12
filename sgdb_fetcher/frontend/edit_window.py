from gi.repository import Gdk, GdkPixbuf, Gtk

from ..backend.image_manager import download_image, get_image
from ..backend.sgdb import get_image_url
from ..backend.sqlite import get_game
from ..configuration.constants import IMAGE_TYPE, SGDB_ID_ERROR_MSG
from ..frontend.dialogs import create_alert_dialog
from ..frontend.download_window import DownloadWindow
from ..frontend.search_window import SearchWindow


class EditWindow(Gtk.Window):
    def __init__(self, id: str, slug: str) -> None:
        super().__init__(
            title="Edit Window",
            modal=True,
            width_request=600,
            height_request=400,
            resizable=False,
        )
        # VARIABLES
        self.data: dict[str, str] = get_game(id=int(id))

        # MAIN BOX
        main_box: Gtk.Box = Gtk.Box(
            orientation="vertical", spacing=5, hexpand=True, vexpand=True
        )
        self.set_child(child=main_box)

        # TOOLBOX
        tool_box: Gtk.Box = Gtk.Box(
            orientation="horizontal", spacing=5, hexpand=True, css_classes=["toolbox"]
        )

        main_box.append(child=tool_box)

        self.id_entry: Gtk.Entry = Gtk.Entry(
            editable=False,
            placeholder_text="Enter your SteamGridDB ID here.",
            hexpand=True,
        )

        tool_box.append(child=self.id_entry)

        search_button: Gtk.Button = Gtk.Button(label="Search", css_classes=["toolbox"])
        _ = search_button.connect("clicked", self.open_search_window)

        tool_box.append(search_button)

        download_button: Gtk.Button = Gtk.Button(
            label="Download all images", css_classes=["toolbox"]
        )
        _ = download_button.connect("clicked", self.download_all_image)

        tool_box.append(download_button)

        # IMGBOX
        img_box: Gtk.Box = Gtk.Box(
            orientation="horizontal",
            halign="center",
            valign="center",
            vexpand=True,
            hexpand=True,
            spacing=20,
        )
        main_box.append(child=img_box)
        # Three buttons are created, each containing its respective image.
        self.coverart_button: GameButton = GameButton(
            slug=self.data["slug"], type=IMAGE_TYPE.COVERTART
        )
        _ = self.coverart_button.connect(
            "clicked", self.open_download_window, IMAGE_TYPE.COVERTART
        )

        img_box.append(child=self.coverart_button)

        self.banner_button: GameButton = GameButton(
            slug=self.data["slug"], type=IMAGE_TYPE.BANNER
        )
        _ = self.banner_button.connect(
            "clicked", self.open_download_window, IMAGE_TYPE.BANNER
        )

        img_box.append(child=self.banner_button)

        self.icon_button: GameButton = GameButton(
            slug=self.data["slug"], type=IMAGE_TYPE.ICON
        )
        _ = self.icon_button.connect(
            "clicked", self.open_download_window, IMAGE_TYPE.ICON
        )

        img_box.append(child=self.icon_button)

        self.update_widgets()

    # OPEN SEARCH WINDOW
    def open_search_window(self, _btn: Gtk.Button) -> None:
        search_window: SearchWindow = SearchWindow(
            id=self.data["id"], name=self.data["name"]
        )
        _ = search_window.connect("close-request", self.on_close_search_window)
        search_window.present()

    # OPEN DOWNLOAD WINDOW
    def open_download_window(self, _btn: Gtk.Button, image_type: int) -> None:
        id: str = self.id_entry.get_text()
        if not id:
            create_alert_dialog(parent=self, title="Error", message=SGDB_ID_ERROR_MSG)
            return
        download_window: DownloadWindow = DownloadWindow(
            sgdb_id=self.id_entry.get_text(), slug=self.data["slug"], type=image_type
        )
        _ = download_window.connect("close-request", self.on_close_search_window)
        download_window.present()

    # CLOSE CALLBACK
    def on_close_search_window(self, _wind: Gtk.Window) -> None:
        self.update_widgets()

    # UPDATE ALL IMAGES
    def update_widgets(self) -> None:
        self.data = get_game(id=int(self.data["id"]))
        self.id_entry.set_text(
            text=""
            if str(self.data["sgdb_id"]) == "None"
            else str(self.data["sgdb_id"])
        )
        self.coverart_button.update_image()
        self.banner_button.update_image()
        self.icon_button.update_image()

    # DOWNLOAD ALL IMAGES
    def download_all_image(self, _btn: Gtk.Button) -> None:
        id: str = self.id_entry.get_text()
        if not id:
            create_alert_dialog(parent=self, title="Error", message=SGDB_ID_ERROR_MSG)
            return
        slug: str = self.data["slug"]

        for image_type in [IMAGE_TYPE.ICON, IMAGE_TYPE.BANNER, IMAGE_TYPE.COVERTART]:
            url: str | ValueError | dict[str, str] = get_image_url(
                sgdb_id=id, type=image_type, single=True
            )
            if type(url) == str:
                download_image(url=url, slug=slug, type=image_type)
            else:
                create_alert_dialog(
                    parent=self, title="Error", message=SGDB_ID_ERROR_MSG
                )
        self.update_widgets()

# The button responsible for downloading the image
class GameButton(Gtk.Button):
    def __init__(self, slug: str, type: int) -> None:
        super().__init__(valign="center", halign="center", css_classes=["game-button"])
        # Variables
        self.slug: str = slug
        self.type: int = type  # (Icon, Banner, Cover Art)

        # Main Box
        image_box: Gtk.Box = Gtk.Box(orientation="vertical", spacing=5)

        self.set_child(child=image_box)

        # Image based on type (Icon, Banner, Cover Art)
        self.image: Gtk.Picture = Gtk.Picture.new_for_pixbuf(
            pixbuf=get_image(self.slug, self.type)
        )

        image_box.append(child=self.image)

        # The label is defined according to the type.
        title_list: list[str] = ["Coverart", "Banner", "Icon"]
        label: Gtk.Label = Gtk.Label(label=title_list[type])

        image_box.append(child=label)

    # The selected image is downloaded, replacing the other one.
    def update_image(self) -> None:
        pixbuff: GdkPixbuf.Pixbuf | None = get_image(self.slug, self.type)
        if pixbuff:
            self.image.set_paintable(
                paintable=Gdk.Texture.new_for_pixbuf(
                    pixbuf=get_image(self.slug, self.type)
                )
            )
