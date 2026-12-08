# add the little decorations
import io
import random

import cairosvg
import requests
from PIL import Image

from src.logging.logging_config import logging

logger = logging.getLogger(__name__)


def iconify_to_png(prefix: str, name: str, size: int = 64) -> Image.Image | None:
    """Fetch un SVG depuis Iconify et le convertit en PNG."""
    try:
        url = f"https://api.iconify.design/{prefix}/{name}.svg"
        svg_bytes = requests.get(url).content.replace(b"currentColor", b"#ffffff")

        # SVG → PNG via cairosvg
        png_bytes = cairosvg.svg2png(
            bytestring=svg_bytes, output_width=size, output_height=size
        )
        return Image.open(io.BytesIO(png_bytes)).convert("RGBA")  # type: ignore
    except Exception:
        logger.exception("An error occured.")
    return None


def get_icon(icon_name: str) -> list[Image.Image]:
    """Function to get a list of icon corresponding to one icon name"""
    try:
        response = requests.get(
            url="https://api.iconify.design/search",
            params={"query": icon_name, "limit": 5},
        )
        icons = response.json()["icons"]
        imgs = []
        for icon in icons[:4]:
            icon_data = str(icon).split(":")
            prefix = icon_data[0]
            name = icon_data[1]

            im = iconify_to_png(prefix=prefix, name=name)
            if im is not None:
                imgs.append(im)
        return imgs
    except Exception:
        logger.exception("An error occured.")
    return []


def get_icons(icon_name_list: list[str]) -> list[Image.Image]:
    """Function to get the icon list from the icon names list"""
    imgs: list[Image.Image] = []
    for icon_to_search in icon_name_list:
        icons = get_icon(icon_to_search)
        imgs.extend(icons)
        random.shuffle(imgs)
    return imgs


def add_decorations(
    im, deco_list: list[Image.Image], max_top: int, max_bott: int
) -> bool:
    try:
        random.shuffle(deco_list)
        ico_imgs = deco_list[:8]
        bg_width = im.size[0]
        gap = round(bg_width / (len(ico_imgs) if len(ico_imgs) > 0 else 1))
        for i, ico in enumerate(ico_imgs):
            vertical_position = random.randint(max_top, max_bott)
            box = ((round(gap / 2)) + (gap * i), vertical_position)
            rotation_angle = random.randint(-45, 45)
            ico_width = round(ico.width * 0.375)
            ico_height = round(ico.height * 0.375)
            ico = ico.resize((ico_width, ico_height)).rotate(rotation_angle)
            im.paste(ico, box, ico)
        return True
    except Exception:
        logger.exception("An error occured.")
    return False
