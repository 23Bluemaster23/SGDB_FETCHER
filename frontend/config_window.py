


from gi.repository import Gtk

from backend.configparser import get_config, save_config
from configuration.constants import CONFIG_TEMPLATE


class ConfigWindow(Gtk.Window):
    def __init__(self,**kargs):
        super().__init__(**kargs)
        self.config_widgets:dict = {}
        self.set_size_request(500,500)
        self.set_modal(True)
        main_box:Gtk.Box = Gtk.Box(orientation='vertical')
        self.set_child(main_box)
        self.config_box:Gtk.Box = Gtk.Box(orientation='vertical',spacing=5,vexpand=True)
        main_box.append(self.config_box)
        self.create_config_widgets()
        action_box:Gtk.Box = Gtk.Box(orientation='horizontal',spacing=3,halign='end')
        main_box.append(action_box)
        accept_button:Gtk.Button = Gtk.Button(label='Accept')
        action_box.append(accept_button)
        apply_button:Gtk.Button = Gtk.Button(label='Apply')
        apply_button.connect('clicked',self.apply_btn_action)
        action_box.append(apply_button)
        cancel_button:Gtk.Button = Gtk.Button(label='Cancel')
        action_box.append(cancel_button)

    def create_config_widgets(self):

        for section,configs in CONFIG_TEMPLATE.items():
            section_label: Gtk.Label = Gtk.Label(label=section)
            self.config_box.append(section_label)
            for config,type in configs.items():
                box:Gtk.Box = Gtk.Box(orientation='horizontal',spacing=3)
                self.config_box.append(box)
                config_label: Gtk.Label = Gtk.Label(label=config)
                box.append(config_label)
                widget = ''
                if type == 'str':
                    widget:Gtk.Entry = Gtk.Entry(hexpand=True,text=get_config(section,config))
                    box.append(widget)
                elif type == 'dir':
                    widget:Gtk.Entry = Gtk.Entry(hexpand=True,text=get_config(section,config))
                    box.append(widget)
                self.config_widgets[section,config] = [widget,type]

    def save_config(self):
        new_config:dict[str,dict] = {}

        for keys,widget in self.config_widgets.items():
            new_config[keys[0]] = {}
            new_config[keys[0]][keys[1]] = widget[0].get_text()

        save_config(new_config)

    def apply_btn_action(self,_btn):
        self.save_config()
