from gi.repository import Gtk

from backend.image_manager import download_image, get_image
from backend.sgdb import get_image_url
from backend.sqlite import get_game
from configuration.constants import IMAGE_TYPE
from frontend.download_window import DownloadWindow
from frontend.search_window import SearchWindow


class EditWindow(Gtk.Window):
    def __init__(self,id:str,slug:str,**kargs):
        super().__init__(**kargs,title='Edit Window',modal=True,width_request=500,height_request=400)
        self.data = get_game(int(id))
        #MAIN BOX
        main_box:Gtk.Box = Gtk.Box(orientation='vertical',spacing=5)
        self.set_child(main_box)
        #TOOLBOX
        tool_box:Gtk.Box = Gtk.Box(orientation='horizontal',spacing=2,halign='center')
        main_box.append(tool_box)
        self.id_entry: Gtk.Entry = Gtk.Entry(
            editable=False,
            placeholder_text='Enter your SteamGridDB ID here.'
        )
        tool_box.append(self.id_entry)
        search_button:Gtk.Button = Gtk.Button(label='Search')
        download_button:Gtk.Button = Gtk.Button(label='Download all images')
        download_button.connect('clicked',self.download_all_image)
        tool_box.append(download_button)
        search_button.connect('clicked',self.open_search_window)
        tool_box.append(search_button)
        #IMGGRID
        self.img_grid:Gtk.Grid = Gtk.Grid(column_spacing=10,halign='center')
        main_box.append(self.img_grid)
        self.update_widgets()
        edit_coverart_button:Gtk.Button = Gtk.Button(label='Edit')
        edit_coverart_button.connect('clicked',self.open_download_window,IMAGE_TYPE.COVERTART)
        self.img_grid.attach(edit_coverart_button,0,1,1,1)
        edit_banner_button:Gtk.Button = Gtk.Button(label='Edit')
        edit_banner_button.connect('clicked',self.open_download_window,IMAGE_TYPE.BANNER)
        self.img_grid.attach(edit_banner_button,1,1,1,1)
        edit_icon_button:Gtk.Button = Gtk.Button(label='Edit')
        edit_icon_button.connect('clicked',self.open_download_window,IMAGE_TYPE.ICON)
        self.img_grid.attach(edit_icon_button,2,1,1,1)

    def open_search_window(self,_btn):
        search_window:SearchWindow = SearchWindow(self.data['id'],self.data['name'])
        search_window.connect('close-request',self.on_close_search_window)
        search_window.present()
    def open_download_window(self,_btn,image_type:int):

        download_window:DownloadWindow = DownloadWindow(self.id_entry.get_text(),self.data['slug'],image_type)
        download_window.connect('close-request',self.on_close_search_window)
        download_window.present()
    def on_close_search_window(self,_wind):self.update_widgets()
    def update_widgets(self):
        self.data = get_game(self.data['id'])
        self.id_entry.set_text('' if str(self.data['sgdb_id']) == 'None' else str(self.data['sgdb_id']))

        child = self.img_grid.get_first_child()
        while child is not None:
            if isinstance(child,Gtk.Picture):
                self.img_grid.remove(child)
            child = child.get_next_sibling()
        coverart_image:Gtk.Picture = get_image(slug=self.data['slug'],type=IMAGE_TYPE.COVERTART)
        self.img_grid.attach(coverart_image,0,0,1,1)
        banner_image:Gtk.Picture = get_image(slug=self.data['slug'],type=IMAGE_TYPE.BANNER)
        self.img_grid.attach(banner_image,1,0,1,1)
        icon_img:Gtk.Picture = get_image(slug=self.data['slug'],type=IMAGE_TYPE.ICON)
        self.img_grid.attach(icon_img,2,0,1,1)

    def download_all_image(self,_btn):
        sgdb_id:int = int(self.id_entry.get_text())
        download_image(get_image_url(sgdb_id,IMAGE_TYPE.ICON,True),self.data['slug'],IMAGE_TYPE.ICON)
        download_image(get_image_url(sgdb_id,IMAGE_TYPE.BANNER,True),self.data['slug'],IMAGE_TYPE.BANNER)
        download_image(get_image_url(sgdb_id,IMAGE_TYPE.COVERTART,True),self.data['slug'],IMAGE_TYPE.COVERTART)
        self.update_widgets()
