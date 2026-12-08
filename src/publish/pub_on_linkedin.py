from pathlib import Path

from PIL.Image import Image
from sqlmodel import select

from src.database.bucket import SUPABASE_S3_BUCKET_NAME, create_supabase_s3_client
from src.database.database import get_session
from src.database.models.table import PostPublic, Publication, PublicationPublic
from src.database.upload_post_visual import (
    open_image_from_s3,
)
from src.logging.logging_config import logging
from src.publish.add_date import add_date_to_visual
from src.publish.images_to_pdf import pil_images_to_pdf

logger = logging.getLogger(__name__)


def get_visuals(posts: list[PostPublic]) -> list[Image]:
    image_list: list[Image] = []
    try:
        s3_client = create_supabase_s3_client()
        for post in posts:
            if post.visual_name is not None:
                im = open_image_from_s3(
                    s3_client, SUPABASE_S3_BUCKET_NAME, post.visual_name
                )
                if im is not None:
                    add_date_to_visual(img=im)
                    image_list.append(im)
        return image_list
    except Exception:
        logger.exception("Error when trying to Get the visuals.")
    return []


def get_publication(publication_id: int) -> PublicationPublic | None:
    try:
        with get_session() as session:
            statement = select(Publication).where(Publication.id == publication_id)
            pub = session.exec(statement).first()
            return PublicationPublic.model_validate(pub)
    except Exception:
        logger.exception("Error when trying to fetch the publication.")


def make_pdf_file(publication_id: int, pdf_path: Path) -> bool:
    try:
        pub = get_publication(publication_id)
        if pub is not None and pub.validated_posts is not None:
            image_list = get_visuals(pub.validated_posts)
            pil_images_to_pdf(image_list, pdf_path)
            return True
    except Exception:
        logger.exception(
            f"Error when trying Make the pdf file from the post for publication: {publication_id}"
        )
    return False


def post_on_linkedin():
    pass


def publish_the_pdf_on_linkedin(publication_id: int):
    pdf_path = Path("content_to_post.pdf")
    is_pdf_ready = make_pdf_file(publication_id, pdf_path)
    if is_pdf_ready:
        print("Ready for post in linkedin")
        post_on_linkedin()
    else:
        # error
        print("Error")
