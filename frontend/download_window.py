import threading

from gi.repository import Gdk, GdkPixbuf, GLib, Gtk

from backend.image_manager import (
    create_placeholder_image,
    download_image,
    get_image_from_url,
)
from backend.sgdb import get_image_url


class DownloadWindow(Gtk.Window):
    def __init__(self,sgdb_id:str,slug:str,type:int,**kargs):
        super().__init__(modal=True,title='Download Image',width_request=500,height_request=500)
        self.sgdb_id:int = int(sgdb_id)
        self.slug:str = slug
        self.type:int = type
        # OVERLAY
        overlay: Gtk.Overlay = Gtk.Overlay(hexpand=True, vexpand=True)

        self.set_child(overlay)
        scroll:Gtk.ScrolledWindow = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        overlay.set_child(scroll)

        self.image_flow:Gtk.FlowBox = Gtk.FlowBox(
            valign='start',
            max_children_per_line=2,
            min_children_per_line=1,
            row_spacing=10,
            column_spacing=10,
            selection_mode='single'
        )
        self.load_images()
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

    def create_loading_animation(self, picture: Gtk.Picture, overlay: Gtk.Overlay):
        animation: GdkPixbuf.PixbufAnimation = GdkPixbuf.PixbufAnimation.new_from_file(
            "resources/images/loading-spin.gif"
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

    def load_images(self):
        def load_images_target():
            image_urls = get_image_url(self.sgdb_id, self.type, False)
            placeholders: list[GameImage] = []
            for url in image_urls:
                url_data = url | {"slug": self.slug, "type": self.type}
                image: GameImage = GameImage(url_data, self.type, self.close)

                self.image_flow.append(image)
                placeholders.append(image)
            GLib.idle_add(lambda: self.loading_box.set_visible(False))
            for placeholder in placeholders:
                placeholder.set_image_from_url()

        thread = threading.Thread(target=load_images_target, daemon=True)
        thread.start()


class GameImage(Gtk.FlowBoxChild):
    def __init__(self,data:dict,type:int,close_callback,**kargs):
        super().__init__()
        self.data = data
        self.type: int = type
        self.close_callback = close_callback
        main_box:Gtk.Box = Gtk.Box(orientation='vertical')
        self.set_child(main_box)
        self.thumbnail: Gtk.Picture = Gtk.Picture(can_shrink=False)

        main_box.append(self.thumbnail)
        self.select_button: Gtk.Button = Gtk.Button(label="Select", sensitive=False)
        self.select_button.connect("clicked", self.on_select_button_clicked)
        main_box.append(self.select_button)
        self.set_place_holder_image()

    def on_select_button_clicked(self,_btn):
        download_image(self.data['url'],self.data['slug'],self.data['type'])
        self.close_callback()

    def set_place_holder_image(self):
        GLib.idle_add(
            lambda: self.thumbnail.set_paintable(
                Gdk.Texture.new_for_pixbuf(create_placeholder_image(self.type))
            )
        )

    def set_image_from_url(self):
        pixbuff = get_image_from_url(self.data["thumb"], self.type)

        def idle_funcion(pixbuff):
            self.thumbnail.set_paintable(Gdk.Texture.new_for_pixbuf(pixbuff))
            self.select_button.set_sensitive(True)

        if pixbuff is not None:
            GLib.idle_add(idle_funcion, pixbuff)
