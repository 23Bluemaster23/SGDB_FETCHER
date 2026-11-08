from configparser import ConfigParser
from pathlib import Path

from configuration.constants import CONFIG_LOCATION

config = ConfigParser()
def get_config(section:str,option:str):
    config.read(Path(CONFIG_LOCATION).expanduser())
    return config[section][option]

def save_config(new_config:dict):
    config.read_dict(new_config)

    with open(Path(CONFIG_LOCATION).expanduser(),'w') as file:
        config.write(file)

def get_path(path:str):
    return Path.home()/Path(path)

#if __name__ == '__main__':
    #print(get_config('API','token'))
