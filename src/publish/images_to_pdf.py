from pathlib import Path

from PIL import Image

from src.logging.logging_config import logging

logger = logging.getLogger(__name__)


def pil_images_to_pdf(images: list[Image.Image], output_pdf: Path) -> None:
    try:
        if not images:
            raise ValueError("Image list is empty.")

        pages: list[Image.Image] = []

        for img in images:
            img.load()

            if img.mode in ("RGBA", "LA", "P"):
                rgba = img.convert("RGBA")
                background = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
                rgb_img = Image.alpha_composite(background, rgba).convert("RGB")
            else:
                rgb_img = img.convert("RGB")

            pages.append(rgb_img)

        first_page, rest_pages = pages[0], pages[1:]
        output_pdf.parent.mkdir(parents=True, exist_ok=True)

        first_page.save(
            output_pdf,
            format="PDF",
            save_all=True,
            append_images=rest_pages,
            resolution=150.0,
        )
    except Exception:
        logger.exception("An error occured while trying to Convert Images to pdf.")
