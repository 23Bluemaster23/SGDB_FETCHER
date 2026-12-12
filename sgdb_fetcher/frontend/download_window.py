import threading

from gi.repository import Gdk, GdkPixbuf, GLib, Gtk

from ..backend.image_manager import (
    create_placeholder_image,
    download_image,
    get_image_from_url,
    load_icon_from_resources,
)
from ..backend.sgdb import get_image_url
from ..frontend.dialogs import create_alert_dialog


class DownloadWindow(Gtk.Window):
    def __init__(self, sgdb_id: str, slug: str, type: int, **kargs) -> None:
        super().__init__(
            modal=True, title="Download Image", width_request=600, height_request=500
        )
        # Variables
        self.sgdb_id: int = int(sgdb_id)
        self.slug: str = slug
        self.type: int = type  # (Icon, Banner, Cover Art)

        # OVERLAY
        overlay: Gtk.Overlay = Gtk.Overlay(hexpand=True, vexpand=True)

        self.set_child(overlay)
        scroll: Gtk.ScrolledWindow = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        overlay.set_child(scroll)

        # Flowbox is used to create the image gallery.
        self.image_flow: Gtk.FlowBox = Gtk.FlowBox(
            valign="start",
            max_children_per_line=4,
            min_children_per_line=3,
            row_spacing=10,
            column_spacing=10,
            selection_mode="single",
        )

        # The images are starting to load.
        self.load_images()

        # The overlay is displayed while the images are being preloaded.
        self.loading_box: Gtk.Box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            hexpand=True,
            vexpand=True,
            valign="GTK_ALIGN_FILL",
            halign="GTK_ALIGN_FILL",
            css_classes=["loading-overlay"],
        )
        loading_image: Gtk.Picture = Gtk.Picture(
            halign="center", valign="center", hexpand=True, vexpand=True
        )
        self.create_loading_animation(loading_image, overlay)
        self.loading_box.append(loading_image)
        overlay.add_overlay(self.loading_box)
        scroll.set_child(self.image_flow)

    # The loading animation
    def create_loading_animation(self, picture: Gtk.Picture, overlay: Gtk.Overlay):
        animation: GdkPixbuf.PixbufAnimation = GdkPixbuf.PixbufAnimation.new_from_file(
            load_icon_from_resources("loading-spin")
        )
        animation_iter: GdkPixbuf.PixbufAnimationIter = animation.get_iter(None)

        def tick():
            if not overlay.get_visible():
                return GLib.SOURCE_REMOVE
            picture.set_paintable(
                Gdk.Texture.new_for_pixbuf(animation_iter.get_pixbuf())
            )
            animation_iter.advance(None)
            return True

        picture.set_paintable(Gdk.Texture.new_for_pixbuf(animation_iter.get_pixbuf()))
        delay: int = animation_iter.get_delay_time()
        GLib.timeout_add(delay if delay > 0 else 100, tick)

    # Here, the spaces are preloaded while being downloaded one by one via a new thread.
    def load_images(self):
        def load_images_target():
            try:
                image_urls = get_image_url(self.sgdb_id, self.type, False)
                placeholders: list[GameImage] = []
                if type(image_urls) == ValueError:
                    raise image_urls
                for url in image_urls:
                    url_data = url | {"slug": self.slug, "type": self.type}
                    image: GameImage = GameImage(url_data, self.type, self.close)

                    self.image_flow.append(image)
                    placeholders.append(image)
                GLib.idle_add(lambda: self.loading_box.set_visible(False))
                for placeholder in placeholders:
                    placeholder.set_image_from_url()
            except ValueError as e:
                GLib.idle_add(lambda: create_alert_dialog(self, "Error", "Error"))

        thread = threading.Thread(target=load_images_target, daemon=True)
        thread.start()


# Where the image is stored in the gallery
class GameImage(Gtk.FlowBoxChild):
    def __init__(self, data: dict, type: int, close_callback, **kargs):
        super().__init__()
        # Variables
        self.data = data
        self.type: int = type
        self.close_callback = close_callback

        # The button with its corresponding image
        self.button: Gtk.Button = Gtk.Button(
            sensitive=False, hexpand=False, halign="center"
        )

        self.button.connect("clicked", self.on_select_button_clicked)

        self.set_child(self.button)

        main_box: Gtk.Box = Gtk.Box(orientation="vertical")

        self.button.set_child(main_box)

        self.thumbnail: Gtk.Picture = Gtk.Picture(can_shrink=False)

        main_box.append(self.thumbnail)

        self.set_place_holder_image()

    # When the button is pressed, the image is downloaded.
    def on_select_button_clicked(self, _btn):
        download_image(self.data["url"], self.data["slug"], self.data["type"])
        self.close_callback()

    # A placeholder is displayed while the thumbnail is being downloaded.
    def set_place_holder_image(self):
        GLib.idle_add(
            lambda: self.thumbnail.set_paintable(
                Gdk.Texture.new_for_pixbuf(create_placeholder_image(self.type))
            )
        )

    # The selected image is downloaded and the view is updated
    def set_image_from_url(self):
        pixbuff = get_image_from_url(self.data["thumb"], self.type)

        def idle_funcion(pixbuff):
            self.thumbnail.set_paintable(Gdk.Texture.new_for_pixbuf(pixbuff))
            self.button.set_sensitive(True)

        if pixbuff is not None:
            GLib.idle_add(idle_funcion, pixbuff)
        else:
            GLib.idle_add(
                lambda: self.thumbnail.set_paintable(
                    Gdk.Texture.new_for_pixbuf(create_placeholder_image(self.type))
                )
            )
