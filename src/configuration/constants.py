from pathlib import Path

USER_HOME:Path = Path.home()
CONFIG_LOCATION:str = f'{USER_HOME}/.config/sgdb_fetcher/settings.cfg'
DB_LOCATION:str = f'{USER_HOME}/.config/sgdb_fetcher/games.db'
API_HEADER:dict[str,str] = {
    "Authorization": 'Bearer {token}'
}
IMAGE_LOCATION: str = "resources/images"

#IMAGES
class IMAGE_TYPE:
    COVERTART:int = 0
    BANNER:int = 1
    ICON:int = 2

IMAGE_URL:list[str] = [
    "https://www.steamgriddb.com/api/v2/grids/game/{id}",
    "https://www.steamgriddb.com/api/v2/heroes/game/{id}",
    "https://www.steamgriddb.com/api/v2/icons/game/{id}"]

#CONFIG
CONFIG_DEFAULT_VALUE:dict[str,dict[str,str]] = {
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
CONFIG_TYPE:dict[str,dict[str,list[str]]] = {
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

#ERROR MESSAGES
SGDB_TOKEN_ERROR_MSG:str = 'SGDB Token not found.'
SGDB_ID_ERROR_MSG:str = 'ID not found'