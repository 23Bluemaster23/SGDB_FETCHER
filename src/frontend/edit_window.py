from gi.repository import Gdk, Gtk

from backend.image_manager import download_image, get_image
from backend.sgdb import get_image_url
from backend.sqlite import get_game
from configuration.constants import IMAGE_TYPE
from frontend.download_window import DownloadWindow
from frontend.search_window import SearchWindow


class EditWindow(Gtk.Window):
    def __init__(self,id:str,slug:str,**kargs):
        super().__init__(
            **kargs,
            title="Edit Window",
            modal=True,
            width_request=600,
            height_request=400,
            resizable=False,
        )
        self.data = get_game(int(id))

        #MAIN BOX
        main_box: Gtk.Box = Gtk.Box(
            orientation="vertical", spacing=5, hexpand=True, vexpand=True
        )
        self.set_child(main_box)

        #TOOLBOX
        tool_box: Gtk.Box = Gtk.Box(
            orientation="horizontal", spacing=5, hexpand=True, css_classes=["toolbox"]
        )
        main_box.append(tool_box)
        self.id_entry: Gtk.Entry = Gtk.Entry(
            editable=False,
            placeholder_text="Enter your SteamGridDB ID here.",
            hexpand=True,
        )
        tool_box.append(self.id_entry)
        search_button: Gtk.Button = Gtk.Button(label="Search", css_classes=["toolbox"])
        download_button: Gtk.Button = Gtk.Button(
            label="Download all images", css_classes=["toolbox"]
        )
        download_button.connect('clicked',self.download_all_image)
        tool_box.append(download_button)
        search_button.connect('clicked',self.open_search_window)
        tool_box.append(search_button)

        #IMGGRID
        img_box: Gtk.Box = Gtk.Box(
            orientation="horizontal",
            halign="center",
            valign="center",
            vexpand=True,
            hexpand=True,
            spacing=20,
        )
        main_box.append(img_box)

        self.coverart_button: GameButton = GameButton(
            slug=self.data["slug"], type=IMAGE_TYPE.COVERTART
        )
        self.coverart_button.connect(
            "clicked", self.open_download_window, IMAGE_TYPE.COVERTART
        )

        img_box.append(self.coverart_button)

        self.banner_button: GameButton = GameButton(
            slug=self.data["slug"], type=IMAGE_TYPE.BANNER
        )
        self.banner_button.connect(
            "clicked", self.open_download_window, IMAGE_TYPE.BANNER
        )

        img_box.append(self.banner_button)

        self.icon_button: GameButton = GameButton(
            slug=self.data["slug"], type=IMAGE_TYPE.ICON
        )
        self.icon_button.connect("clicked", self.open_download_window, IMAGE_TYPE.ICON)

        img_box.append(self.icon_button)

        self.update_widgets()

    def open_search_window(self,_btn):
        search_window:SearchWindow = SearchWindow(self.data['id'],self.data['name'])
        search_window.connect('close-request',self.on_close_search_window)
        search_window.present()

    def open_download_window(self, _btn, image_type: int):
        download_window:DownloadWindow = DownloadWindow(self.id_entry.get_text(),self.data['slug'],image_type)
        download_window.connect('close-request',self.on_close_search_window)
        download_window.present()

    def on_close_search_window(self, _wind):
        self.update_widgets()

    def update_widgets(self):
        self.data = get_game(self.data['id'])
        self.id_entry.set_text('' if str(self.data['sgdb_id']) == 'None' else str(self.data['sgdb_id']))
        self.coverart_button.update_image()
        self.banner_button.update_image()
        self.icon_button.update_image()

    def download_all_image(self,_btn):
        sgdb_id:int = int(self.id_entry.get_text())
        download_image(get_image_url(sgdb_id,IMAGE_TYPE.ICON,True),self.data['slug'],IMAGE_TYPE.ICON)
        download_image(get_image_url(sgdb_id,IMAGE_TYPE.BANNER,True),self.data['slug'],IMAGE_TYPE.BANNER)
        download_image(get_image_url(sgdb_id,IMAGE_TYPE.COVERTART,True),self.data['slug'],IMAGE_TYPE.COVERTART)
        self.update_widgets()


class GameButton(Gtk.Button):
    def __init__(self, slug: str, type: int, **kargs):
        super().__init__(
            **kargs, valign="center", halign="center", css_classes=["game-button"]
        )
        self.slug: str = slug
        self.type: int = type
        image_box: Gtk.Box = Gtk.Box(orientation="vertical", spacing=5)
        self.set_child(image_box)
        self.image: Gtk.Picture = Gtk.Picture.new_for_pixbuf(
            get_image(self.slug, self.type)
        )
        image_box.append(self.image)
        title_list = ["Coverart", "Banner", "Icon"]
        label: Gtk.Label = Gtk.Label(label=title_list[type])
        image_box.append(label)

    def update_image(self):
        self.image.set_paintable(
            Gdk.Texture.new_for_pixbuf(get_image(self.slug, self.type))
        )
