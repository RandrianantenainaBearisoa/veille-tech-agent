from PIL import ImageFont

from src.logging.logging_config import logging
from src.publish.prep.values import FONT_PATH

logger = logging.getLogger(__name__)


def add_actu_title(draw, title: str) -> bool:
    ### the title
    position = (100, 300)
    color = (77, 185, 195)
    try:
        font = ImageFont.truetype(FONT_PATH, size=40)

        # 1. Measure text to size the background
        bbox = draw.textbbox(position, title, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]

        # 2. Draw rounded-rectangle background
        padding = 12
        radius = 10  # border radius in pixels
        bg_box = (
            position[0] - padding,
            position[1] - padding,
            position[0] + text_w + padding,
            position[1] + text_h + padding,
        )
        draw.rounded_rectangle(bg_box, radius=radius, fill=(255, 255, 255))

        # 3. Draw text on top
        draw.text(position, title, font=font, fill=color)
        return True
    except Exception:
        logger.exception("An error occured.")
    return False


def add_sub_title(draw, sub_title: str):
    ### the title
    position = (100, 360)
    color = (77, 185, 195)
    try:
        font = ImageFont.truetype(FONT_PATH, size=18)

        # 1. Measure text to size the background
        bbox = draw.textbbox(position, sub_title, font=font)
        text_w = bbox[2] - bbox[0]  # 17
        text_h = bbox[3] - bbox[1]  # 25

        # 2. Draw rounded-rectangle background
        padding = 12
        radius = 10  # border radius in pixels
        bg_box = (
            position[0] - padding,
            position[1] - padding,
            position[0] + text_w + padding,
            position[1] + text_h + padding,
        )
        draw.rounded_rectangle(bg_box, radius=radius, fill=(255, 255, 255))

        # 3. Draw text on top
        draw.text(position, sub_title, font=font, fill=color)
        return True
    except Exception:
        logger.exception("An error occured.")
    return False


def wrap_text(draw, text: str, font, max_width) -> str | None:
    text = text.replace("\n", " ")
    words = text.split(" ")
    lines, current = [], ""
    try:
        for word in words:
            test = f"{current} {word}".strip()
            if draw.textlength(test, font=font) <= max_width:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return "\n".join(lines)
    except Exception:
        logger.exception("An error occured.")


def add_paragraph(draw, paragraph: str):
    font = ImageFont.truetype(FONT_PATH, size=18)
    wrapped_text = wrap_text(draw, paragraph, font, 800)
    if wrapped_text is not None:
        draw.multiline_text(
            (120, 400),
            str(wrapped_text),
            font=font,
            fill=(255, 255, 255),
            spacing=6,
            align="justify",
        )
        return True
    return False
