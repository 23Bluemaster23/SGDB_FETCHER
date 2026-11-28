import requests

from backend import configparser
from configuration.constants import API_HEADER, IMAGE_TYPE


def get_header():
    header = API_HEADER
    sgdb_token: str = configparser.get_config("API", "token")
    if not sgdb_token:
        raise ValueError
    header["Authorization"] = header["Authorization"].format(token=sgdb_token)
    return header
def search_game(term:str):
    try:
        res = requests.get(
            f"https://www.steamgriddb.com/api/v2/search/autocomplete/{term}",
            headers=get_header(),
        )
        return res.json()
    except ValueError as e:
        return e
def get_image_url(sgdb_id:int,type:int,single:bool):
    res = {}
    try:
        if type == IMAGE_TYPE.COVERTART:
            res = requests.get(
                f"https://www.steamgriddb.com/api/v2/grids/game/{sgdb_id}",
                headers=get_header(),
            ).json()
        elif type == IMAGE_TYPE.BANNER:
            res = requests.get(
                f"https://www.steamgriddb.com/api/v2/heroes/game/{sgdb_id}",
                headers=get_header(),
            ).json()
        elif type == IMAGE_TYPE.ICON:
            res = requests.get(
                f"https://www.steamgriddb.com/api/v2/icons/game/{sgdb_id}",
                headers=get_header(),
            ).json()

        if single:
            res = res["data"][0]["url"]
        else:
            res = res["data"]
        return res
    except ValueError as e:
        return e


