from requests.models import Response


from typing import Any


import requests

from ..backend import configparser
from ..configuration.constants import API_HEADER, IMAGE_TYPE, IMAGE_URL


def get_header() -> dict[Any, Any]:
    header: dict[Any, Any] = API_HEADER
    sgdb_token: str = configparser.get_config("API", "token")
    if not sgdb_token:
        raise ValueError()
    header["Authorization"] = header["Authorization"].format(token=sgdb_token)
    return header


def search_game(term: str) -> dict[str, str] | ValueError:
    try:
        res: Response = requests.get(
            url=f"https://www.steamgriddb.com/api/v2/search/autocomplete/{term}",
            headers=get_header(),
        )
        data: dict[str, str] = res.json()
        return data
    except ValueError as e:
        return e


def get_image_url(sgdb_id: str, type: int, single: bool) -> dict[str, str] | str |ValueError:
    res: dict[str, str] = {}
    id: int = int(sgdb_id)
    try:
        res= requests.get(
            url=IMAGE_URL[type].format(id=id), headers=get_header()
        ).json()

        
        if single:
            return res['data'][0]['url']
        return res['data']
    except ValueError as e:
        return e
