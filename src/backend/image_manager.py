import io
from pathlib import Path

import gi
import requests
from gi.repository import GdkPixbuf, Gtk
from PIL import Image

from backend import configparser
from backend.utils import get_real_path
from configuration.constants import IMAGE_LOCATION, IMAGE_TYPE


def download_image(url: str, slug, type: int):
    try:
        size = [100, 100]
        file_name: str = "image.jpg"
        format = "JPEG"
        if type == IMAGE_TYPE.COVERTART:
            size = [792, 1056]
            file_name = configparser.get_config("IMG", "coverart") + slug + ".jpg"
            format = "JPEG"
        elif type == IMAGE_TYPE.BANNER:
            size = [736, 276]
            file_name = configparser.get_config("IMG", "banner") + slug + ".jpg"
            format = "JPEG"
        elif type == IMAGE_TYPE.ICON:
            size = [512, 512]
            file_name = (
                configparser.get_config("IMG", "icon") + "lutris_" + slug + ".png"
            )
            format = "PNG"
        data = requests.get(url, stream=True).content
        stream = io.BytesIO(data)
        image = Image.open(stream)
        image = image.resize(size)
        if format == "JPEG":
            image = image.convert("RGB")
        image.save(file_name, format=format)
    except Exception as e:
        print(e)


def create_placeholder_image(type: int):
    size = [100, 100]
    if type == IMAGE_TYPE.COVERTART:
        size = [164, 252]
    elif type == IMAGE_TYPE.BANNER:
        size = [184, 69]
    elif type == IMAGE_TYPE.ICON:
        size = [48, 48]

    pixbuff: GdkPixbuf.Pixbuf = GdkPixbuf.Pixbuf.new(
        GdkPixbuf.Colorspace.RGB, False, 8, size[0], size[1]
    )
    pixbuff.fill(0x2A2A2EFF)
    return pixbuff


def get_image_from_url(url: str, type: int):
    try:
        size = [100, 100]
        if type == IMAGE_TYPE.COVERTART:
            size = [164, 252]
        elif type == IMAGE_TYPE.BANNER:
            size = [184, 69]
        elif type == IMAGE_TYPE.ICON:
            size = [48, 48]
        data = requests.get(url, stream=True, timeout=15)
        data.raise_for_status()
        with Image.open(io.BytesIO(data.content)) as image:
            image.resize(size, Image.Resampling.LANCZOS)
            image.convert("RGBA")
            image_buffer = io.BytesIO()
            image.save(image_buffer, format="PNG")
            image_bytes = image_buffer.getvalue()
            pix_loader: GdkPixbuf.PixbufLoader = GdkPixbuf.PixbufLoader.new_with_type(
                "png"
            )

            pix_loader.write(image_bytes)
            pix_loader.close()
            pixbuf = pix_loader.get_pixbuf().scale_simple(
                size[0], size[1], GdkPixbuf.InterpType.BILINEAR
            )
            return pixbuf

    except Exception as e:
        return None


def get_image(slug: str, type: int):
    file_name: str = ""
    pixbuff = ""
    size: list[int] = [0, 0]
    if type == IMAGE_TYPE.COVERTART:
        file_name = configparser.get_config("IMG", "coverart") + slug + ".jpg"
        size = [164, 252]
    elif type == IMAGE_TYPE.BANNER:
        file_name = configparser.get_config("IMG", "banner") + slug + ".jpg"
        size = [184, 69]
    elif type == IMAGE_TYPE.ICON:
        file_name = configparser.get_config("IMG", "icon") + "lutris_" + slug + ".png"
        size = [48, 48]

    if not Path(file_name).exists():
        pixbuff = GdkPixbuf.Pixbuf.new(
            GdkPixbuf.Colorspace.RGB, True, 8, size[0], size[1]
        )
        pixbuff.fill(0xFFFFFFFF)
    else:
        pixbuff = GdkPixbuf.Pixbuf.new_from_file_at_size(file_name, size[0], size[1])

    return pixbuff


def load_icon_from_resources(icon: str):
    image_path: Path = get_real_path(IMAGE_LOCATION)
    print(image_path)
    return next((p for p in image_path.rglob(icon + ".*") if p.is_file()), None)
