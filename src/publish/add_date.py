from PIL import Image, ImageDraw

from src.publish.prep.add_badges import add_date_on_top


def add_date_to_visual(img: Image.Image):
    draw = ImageDraw.Draw(img)
    add_date_on_top(draw=draw)
