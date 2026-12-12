import io
from pathlib import Path

import requests
from gi.repository import GdkPixbuf, Gtk
from PIL import Image, ImageFile

from ..backend import configparser
from ..backend.utils import get_real_path
from ..configuration.constants import IMAGE_LOCATION, IMAGE_TYPE


# Download image from given url and according to its type
def download_image(url: str, slug, type: int) -> None:
    try:
        # VARIABLES
        size: list[int] = [100, 100]
        file_name: str = "image.jpg"
        format = "JPEG"

        #DEFINE VARIABLES BASED ON IMAGE TYPE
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
        
        #OBTAIN THE IMAGE DATA
        data: bytes = requests.get(url=url, stream=True).content
        stream: io.BytesIO = io.BytesIO(initial_bytes=data)

        #USE PIL TO SAVE IT AS AN IMAGE
        image: ImageFile.ImageFile = Image.open(fp=stream)
        image = image.resize(size=size)
        if format == "JPEG":
            image = image.convert(mode="RGB")
        image.save(file_name, format=format)
    except Exception as e:
        print(e)

# create a placeholder image
def create_placeholder_image(type: int) -> GdkPixbuf.Pixbuf | None:
    size: list[int] = [100, 100]
    if type == IMAGE_TYPE.COVERTART:
        size = [164, 252]
    elif type == IMAGE_TYPE.BANNER:
        size = [184, 69]
    elif type == IMAGE_TYPE.ICON:
        size = [48, 48]

    pixbuff: GdkPixbuf.Pixbuf | None = GdkPixbuf.Pixbuf.new(
        colorspace=GdkPixbuf.Colorspace.RGB,
        has_alpha=False,
        bits_per_sample=8,
        width=size[0],
        height=size[1],
    )
    
    pixbuff.fill(pixel=0x2A2A2EFF)
    return pixbuff

# Create a pixbuf using image from a url
def get_image_from_url(url: str, type: int) -> GdkPixbuf.Pixbuf | None:
    try:
        size: list[int] = [100, 100]
        if type == IMAGE_TYPE.COVERTART:
            size = [164, 252]
        elif type == IMAGE_TYPE.BANNER:
            size = [184, 69]
        elif type == IMAGE_TYPE.ICON:
            size = [48, 48]
        data: requests.Response = requests.get(url, stream=True, timeout=15)
        data.raise_for_status()
        with Image.open(fp=io.BytesIO(initial_bytes=data.content)) as image:
            image_buffer: io.BytesIO = io.BytesIO()
            image.save(fp=image_buffer, format="PNG")
            image_bytes: bytes = image_buffer.getvalue()
            pix_loader: GdkPixbuf.PixbufLoader = GdkPixbuf.PixbufLoader.new_with_type(
                image_type="png"
            )

            _ = pix_loader.write(buf=image_bytes)
            _ = pix_loader.close()
            pixbuf: Pixbuf | None = pix_loader.get_pixbuf().scale_simple(
                dest_width=size[0],
                dest_height=size[1],
                interp_type=GdkPixbuf.InterpType.BILINEAR,
            )
            return pixbuf

    except Exception as e:
        return None

# Create a pixbuf with the local game image
def get_image(slug: str, type: int) -> GdkPixbuf.Pixbuf | None:
    file_name: str = ""
    pixbuff = ""
    size: list[int] = [0, 0]
    if type == IMAGE_TYPE.COVERTART:
        file_name = (
            configparser.get_config(section="IMG", option="coverart") + slug + ".jpg"
        )
        size = [164, 252]
    elif type == IMAGE_TYPE.BANNER:
        file_name = (
            configparser.get_config(section="IMG", option="banner") + slug + ".jpg"
        )
        size = [184, 69]
    elif type == IMAGE_TYPE.ICON:
        file_name = (
            configparser.get_config(section="IMG", option="icon")
            + "lutris_"
            + slug
            + ".png"
        )
        size = [48, 48]

    if not Path(file_name).exists():
        pixbuff = GdkPixbuf.Pixbuf.new(
            colorspace=GdkPixbuf.Colorspace.RGB,
            has_alpha=True,
            bits_per_sample=8,
            width=size[0],
            height=size[1],
        )
        pixbuff.fill(0xFFFFFFFF)
    else:
        pixbuff = GdkPixbuf.Pixbuf.new_from_file_at_size(
            filename=file_name, width=size[0], height=size[1]
        )

    return pixbuff

# Get the file path of a program resource
def load_icon_from_resources(icon: str) -> Path | None:
    image_path: Path = get_real_path(IMAGE_LOCATION)
    return next((p for p in image_path.rglob(pattern=icon + ".*") if p.is_file()), None)
