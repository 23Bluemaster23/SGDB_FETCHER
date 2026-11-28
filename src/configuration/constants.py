from pathlib import Path

USER_HOME:Path = Path.home()
CONFIG_LOCATION:str = f'{USER_HOME}/.config/sgdb_fetcher/settings.cfg'
DB_LOCATION:str = f'{USER_HOME}/.config/sgdb_fetcher/games.db'
API_HEADER:dict = {
    "Authorization": 'Bearer {token}'
}
IMAGE_LOCATION: str = "resources/images"


class IMAGE_TYPE:
    COVERTART:int = 0
    BANNER:int = 1
    ICON:int = 2

CONFIG_DEFAULT_CONFIG:dict[str,dict[str,str]] = {
    "API":{
        "token":'',
    },
    "DB":{
        "lutris":f'{USER_HOME}/.local/share/lutris/pga.db',
    },
    "IMG":{
        "coverart":f'{USER_HOME}/.local/share/lutris/coverart/',
        "banner":f'{USER_HOME}/.local/share/lutris/banners/',
        "icon":f'{USER_HOME}/.local/share/icons/hicolor/128x128/',
    }
}
CONFIG_TYPE:dict[str,dict[str,list]] = {
    "API":{
        "token":['str'],
    },
    "DB":{
        "lutris":['file','*.db','DB file'],
    },
    "IMG":{
        "coverart":['dir'],
        "banner":['dir'],
        "icon":['dir'],
    }
}
