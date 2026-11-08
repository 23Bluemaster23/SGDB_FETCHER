import requests

from backend import configparser
from configuration.constants import API_HEADER, IMAGE_TYPE


def get_header():
    header  = API_HEADER
    header['Authorization'] = header['Authorization'].format(token = configparser.get_config('API','token'))
    print(header)
    return header
def search_game(term:str):

    res = requests.get(f'https://www.steamgriddb.com/api/v2/search/autocomplete/{term}',headers=get_header())

    return res.json()
def get_image_url(sgdb_id:int,type:int,single:bool):
    res = {}
    if type == IMAGE_TYPE.COVERTART:
        res = requests.get(f'https://www.steamgriddb.com/api/v2/grids/game/{sgdb_id}',headers=get_header()).json()
    elif type == IMAGE_TYPE.BANNER:
        res = requests.get(f'https://www.steamgriddb.com/api/v2/heroes/game/{sgdb_id}',headers=get_header()).json()
    elif type == IMAGE_TYPE.ICON:
        res = requests.get(f'https://www.steamgriddb.com/api/v2/icons/game/{sgdb_id}',headers=get_header()).json()

    if single:res = res['data'][0]['url']
    else:res = res['data']

    return res

if __name__ == '__main__':
    pass
    #print(search_game('mario'))
    #print(get_icon(10))
    #print(get_coverart(10))
    #print(get_banner_url(10))
