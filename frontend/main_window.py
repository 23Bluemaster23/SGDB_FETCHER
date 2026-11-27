

from collections.abc import Callable

import gi

from backend.configparser import check_config_file
from backend.image_manager import get_image
from backend.sqlite import get_games, update_game_database
from frontend.config_window import ConfigWindow
from frontend.edit_window import EditWindow

gi.require_version("Gtk", "4.0")

from gi.repository import Gtk


class MainWindow(Gtk.ApplicationWindow):
    def __init__(self, **kargs):
        super().__init__(**kargs, title="SGDB FETCHER")
        self.set_size_request(500,500)
        #MainBox Created
        main_box:Gtk.Box = Gtk.Box(orientation='vertical')
        self.set_child(main_box)

        #ToolBox Created
        tool_box:Gtk.Box = Gtk.Box(orientation='horizontal',halign=Gtk.Align.END,spacing=3)
        main_box.append(tool_box)

        #ToolBox Buttons
        update_button:Gtk.Button = Gtk.Button(label="Update Database")
        update_button.connect('clicked',self.update_game_box)
        tool_box.append(update_button)
        option_button:Gtk.Button = Gtk.Button(label="Options")
        option_button.connect('clicked',self.open_config_window)
        tool_box.append(option_button)

        #Separator
        separator:Gtk.Separator = Gtk.Separator(orientation='horizontal')
        main_box.append(separator)
        #Scrolled Window and GameBox
        scrolled = Gtk.ScrolledWindow(hexpand=True,vexpand=True)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        self.game_box:Gtk.Box = Gtk.Box(orientation='vertical',spacing=10)
        scrolled.set_child(self.game_box)
        main_box.append(scrolled)

        #check files location
        self.check_file_location()

        #update game box
        self.update_game_box()

    def check_file_location(self):
        check_config_file()

    def update_game_box(self,_btn=None):
        update_game_database()
        games:list = get_games()

        child = self.game_box.get_first_child()

        while child is not None:
            self.game_box.remove(child)
            child = self.game_box.get_first_child()

        for game in games:
            game_widget:Game = Game(game,self.update_game_box)
            self.game_box.append(game_widget)

    def open_config_window(self,_btn):
        config_window:ConfigWindow = ConfigWindow()
        config_window.present()

class Game(Gtk.Box):
    def __init__(self,data,callback:Callable,**kargs):
        super().__init__(**kargs,orientation='horizontal',spacing=5)
        self.callback:Callable= callback
        self.add_css_class('game-card')
        self.id:str = data['id']
        self.slug:str = data['slug']
        game_image:Gtk.Picture = get_image(self.slug,2)
        self.append(game_image)
        game_image.set_can_shrink(False)
        #GAME DATA
        game_data:Gtk.Box = Gtk.Box(orientation='vertical',hexpand=True,spacing=5)
        self.append(game_data)
        name_label:Gtk.Label = Gtk.Label(label=data[1],halign='start')
        game_data.append(name_label)
        launcher_label:Gtk.Label = Gtk.Label(label=data[3],halign='start')
        game_data.append(launcher_label)
        edit_button:Gtk.Button = Gtk.Button(label='Edit')
        edit_button.add_css_class('game-card')
        edit_button.connect('clicked',self.open_edit_window)
        self.append(edit_button)

    def open_edit_window(self,_btn):
        edit_window:EditWindow = EditWindow(self.id,self.slug)
        edit_window.connect('close-request',self.callback)
        edit_window.present()
