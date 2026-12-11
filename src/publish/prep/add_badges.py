# add the date and the categories
from PIL import ImageFont

from src.logging.logging_config import logging
from src.publish.prep.values import FONT_PATH, TechCat
from src.utils.utils import get_now_datetime_utc_3

logger = logging.getLogger(__name__)


def get_date_to_show() -> str:
    try:
        today = ""
        now_datetime = get_now_datetime_utc_3()
        if now_datetime is not None:
            today_date = now_datetime.date()
            today = today_date.strftime("%d - %m - %Y")
        return today
    except Exception:
        logger.exception("An error occured.")
    return ""


def add_date_on_top(draw) -> bool:
    try:
        today = get_date_to_show()
        position = (850, 24)
        color = (255, 255, 255)
        font = ImageFont.truetype(FONT_PATH, size=30)
        draw.text(position, today, fill=color, font=font)
        return True
    except Exception:
        logger.exception("An error occured.")
    return False


def add_category(draw, category: TechCat, position) -> int | None:
    try:
        color = (255, 255, 255)
        font = ImageFont.truetype(FONT_PATH, size=18)

        # 1. Measure text to size the background
        bbox = draw.textbbox(position, category["name"], font=font)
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
        draw.rounded_rectangle(bg_box, radius=radius, fill=category["color"])
        # 3. Draw text on top
        draw.text(position, category["name"], font=font, fill=color)

        return bg_box[2] - bg_box[0] + 10
    except Exception:
        logger.exception("An error occured.")
    return None
