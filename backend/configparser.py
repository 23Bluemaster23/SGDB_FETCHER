from configparser import ConfigParser
from pathlib import Path

from configuration.constants import CONFIG_DEFAULT_CONFIG, CONFIG_LOCATION

config = ConfigParser()
def check_config_file():
    config_path:Path = Path(CONFIG_LOCATION)
    if not config_path.is_file():
        config_path.parent.mkdir(parents=True,exist_ok=True)

        config.read_dict(CONFIG_DEFAULT_CONFIG)
        with open(config_path.expanduser(),'w') as file:
            config.write(file)

def get_config(section:str,option:str):
    config.read(Path(CONFIG_LOCATION).expanduser())
    return config[section][option]

def save_config(new_config:dict):
    config.read_dict(new_config)

    with open(Path(CONFIG_LOCATION),'w') as file:
        config.write(file)

def get_path(path:str):
    return Path.home()/Path(path)

#if __name__ == '__main__':
    #print(get_config('API','token'))
