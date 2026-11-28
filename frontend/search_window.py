from gi.repository import Gtk

from backend.sgdb import search_game
from backend.sqlite import set_game_data
from frontend.dialogs import create_alert_dialog


class SearchWindow(Gtk.Window):
    def __init__(self,id:str,name:str,**kargs):
        self.id:str = id
        super().__init__(**kargs,title='Edit Window',modal=True,width_request=500,height_request=400)
        #MAIN BOX
        main_box:Gtk.Box = Gtk.Box(orientation='vertical',spacing=5,hexpand=True)
        self.set_child(main_box)
        #TOOLBOX
        tool_box:Gtk.Box = Gtk.Box(orientation='horizontal',spacing=2,hexpand=True)
        main_box.append(tool_box)
        self.name_entry:Gtk.Entry = Gtk.Entry(hexpand=True)
        self.name_entry.set_text(name)
        tool_box.append(self.name_entry)
        search_button:Gtk.Button = Gtk.Button(label='Search')
        search_button.connect('clicked',self.get_search_results)
        tool_box.append(search_button)
        #Scrolled Window and name_box
        scrolled = Gtk.ScrolledWindow(hexpand=True,vexpand=True)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.name_box:Gtk.Box = Gtk.Box(orientation='vertical',spacing=10)
        scrolled.set_child(self.name_box)
        main_box.append(scrolled)

    def get_search_results(self,_btn):
        try:
            search_request = search_game(self.name_entry.get_text())
            if type(search_request) == ValueError:
                raise search_request
            self.update_name_box(search_request["data"])
        except ValueError:
            create_alert_dialog(self, "Error", "Error")

    def update_name_box(self,data):
        child = self.name_box.get_first_child()
        while child is not None:
            self.name_box.remove(child)
            child = self.name_box.get_first_child()
        for game in data:
            game_name:GameName = GameName(game['name'],game['id'],self.id,self.close_window)
            self.name_box.append(game_name)

    def close_window(self):
        self.close()

class GameName(Gtk.Box):
    def __init__(self,name:str,id_sgdb:str,id_game:str,close_callback,**kargs):
        super().__init__(**kargs,orientation='horizontal')
        self.close_callback = close_callback
        self.id_game:str = id_game
        name_box:Gtk.Box = Gtk.Box(orientation='vertical',hexpand=True)
        self.append(name_box)
        name_label:Gtk.Label=Gtk.Label(label=name)
        name_box.append(name_label)
        self.id_label:Gtk.Label=Gtk.Label(label=str(id_sgdb))
        name_box.append(self.id_label)
        select_button:Gtk.Button = Gtk.Button(label='Select')
        select_button.connect('clicked',self.update_sgdb_id)
        self.append(select_button)

    def update_sgdb_id(self,_btn):
        set_game_data(int(self.id_game),'sgdb_id',self.id_label.get_label())
        self.close_callback()
