from backend import configparser
import requests
import gi
from gi.repository import Gtk,GdkPixbuf
from configuration.constants import IMAGE_TYPE
from pathlib import Path

def download_image(url:str,type:int):
    size = [100,100]
    file_name:str = 'image.jpg'
    if type == IMAGE_TYPE.COVERTART:
        size = [264,352]
        file_name = 'super' + '.jpg'
    elif type == IMAGE_TYPE.BANNER:
        size = [184,69]
        file_name = 'duper' + '.jpg'
    elif type == IMAGE_TYPE.ICON:
        size = [128,128]
        file_name = 'ultra' + '.png'
    data = requests.get(url,stream=True).raw
    image = Image.open(fp =data)
    image = image.resize(size)
    image.save(file_name)

def get_image(slug:str,type:int):
    file_name:str = ""
    pixbuff = ""
    size:list[int] = [0,0]
    if type == IMAGE_TYPE.COVERTART:
        file_name = configparser.get_config("IMG","coverart") + slug + '.jpg'
        size = [100,200]
    elif type == IMAGE_TYPE.BANNER:
        file_name = configparser.get_config("IMG","banner") + slug + '.jpg'
        size = [200,100]
    elif type == IMAGE_TYPE.ICON:
        file_name = configparser.get_config("IMG","icon") +'lutris_'+ slug + '.png'
        size = [48,48]

    if not Path(file_name).exists():
        pixbuff = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB,True,8,size[0],size[1])
        pixbuff.fill(0xFFFFFFFF)
    else:
        pixbuff = GdkPixbuf.Pixbuf.new_from_file_at_size(file_name,size[0],size[1])

    return Gtk.Picture.new_for_pixbuf(pixbuff)
# if __name__ == '__main__':
#     download_image("https://media.geeksforgeeks.org/wp-content/uploads/20221014220743/karma.png",IMAGE_TYPE.ICON)
