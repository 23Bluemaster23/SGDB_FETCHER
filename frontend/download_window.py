import threading

from gi.repository import GLib, Gtk

from backend.image_manager import download_image, get_image_from_url
from backend.sgdb import get_image_url


class DownloadWindow(Gtk.Window):
    def __init__(self,sgdb_id:str,slug:str,type:int,**kargs):
        super().__init__(modal=True,title='Download Image',width_request=500,height_request=500)
        self.sgdb_id:int = int(sgdb_id)
        self.slug:str = slug
        self.type:int = type

        scroll:Gtk.ScrolledWindow = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)


        self.image_flow:Gtk.FlowBox = Gtk.FlowBox(
            valign='start',
            max_children_per_line=2,
            min_children_per_line=1,
            row_spacing=10,
            column_spacing=10,
            selection_mode='single'
        )
        self.load_images_thread()

        scroll.set_child(self.image_flow)
        self.set_child(scroll)

    def load_images(self):
        image_urls = get_image_url(self.sgdb_id,self.type,False)

        for url in image_urls:
            url_data = url | {'slug':self.slug,'type':self.type}
            image:GameImage = GameImage(url_data,self.type,self.close)
            GLib.idle_add(lambda:self.image_flow.append(image))

    def load_images_thread(self):
        thread = threading.Thread(target=self.load_images, daemon=True)
        thread.start()


class GameImage(Gtk.FlowBoxChild):
    def __init__(self,data:dict,type:int,close_callback,**kargs):
        super().__init__()
        self.data = data
        self.close_callback = close_callback
        main_box:Gtk.Box = Gtk.Box(orientation='vertical')
        self.set_child(main_box)
        thumbnail:Gtk.Picture = get_image_from_url(self.data['thumb'],type)
        thumbnail.set_can_shrink(False)
        thumbnail.set_vexpand(False)
        thumbnail.set_valign('center')
        thumbnail.set_halign('center')
        thumbnail.set_hexpand(False)
        main_box.append(thumbnail)
        select_button:Gtk.Button = Gtk.Button(label='Select')
        select_button.connect('clicked',self.on_select_button_clicked)
        main_box.append(select_button)

    def on_select_button_clicked(self,_btn):
        download_image(self.data['url'],self.data['slug'],self.data['type'])
        self.close_callback()
