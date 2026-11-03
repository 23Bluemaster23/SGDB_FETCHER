from configparser import ConfigParser

from configuration.constants import CONFIG_LOCATION

config = ConfigParser()
def get_config(section:str,option:str):
    config.read(CONFIG_LOCATION)
    return config[section][option]

def save_config(new_config:dict):
    config.read_dict(new_config)

    with open(CONFIG_LOCATION,'w') as file:
        config.write(file)

#if __name__ == '__main__':
    #print(get_config('API','token'))
