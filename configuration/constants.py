CONFIG_LOCATION:str = "~/.config/sgdb_fetcher/settings.cfg"
DB_LOCATION:str = "~/.config/sgdb_fetcher/games.db"
API_HEADER:dict = {
    "Authorization": 'Bearer {token}'
}

class IMAGE_TYPE:
    COVERTART:int = 0
    BANNER:int = 1
    ICON:int = 2

CONFIG_TEMPLATE:dict[str,dict[str,str]] = {
    "API":{
        "token":'str',
    },
    "DB":{
        "lutris":'dir',
    },
    "IMG":{
        "coverart":'dir',
        "banner":'dir',
        "icon":'dir',
    }
}
