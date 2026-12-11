import random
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
from src.publish.linked_in_post import (
    # delete_post,
    post_comment,
    publish_post,
    upload_pdf,
)
from src.publish.prep.add_badges import get_date_to_show
from src.utils.utils import get_now_datetime_utc_3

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


def make_pdf_file(pub: PublicationPublic, pdf_path: Path) -> bool:
    try:
        if pub is not None and pub.validated_posts is not None:
            image_list = get_visuals(pub.validated_posts)
            pil_images_to_pdf(image_list, pdf_path)
            return True
    except Exception:
        logger.exception(
            "Error when trying Make the pdf file from the post for publication."
        )
    return False


def get_hashtags():
    technology = [
        "#Technology",
        "#Innovation",
        "#TechTrends",
    ]
    ia_data = [
        "#ArtificialIntelligence",
        "#MachineLearning",
        "#DataScience",
        "#GenerativeAI",
    ]
    veille = [
        "#VeilleTechnologique",
        "#VeilleStrategique",
        "#TechNews",
        "#TechWatch",
    ]

    index_1, index_2, index_3 = (
        random.randint(0, 2),
        random.randint(0, 3),
        random.randint(0, 3),
    )

    hashtags = [technology[index_1], ia_data[index_2], veille[index_3]]
    random.shuffle(hashtags)
    return hashtags


def make_post_caption(pub: PublicationPublic):
    utc_3_date = get_date_to_show()
    # hashtags = get_hashtags()
    pub_date = (
        f"du {utc_3_date.replace(' - ', '/')}" if utc_3_date != "" else "d'aujourd'hui"
    )
    # caption = (
    #     f"{pub.accroche} {pub_date}\n(Sources en commentaire)\n{' '.join(hashtags)}"
    # )
    caption = f"{pub.accroche} {pub_date} (Sources en commentaire)"
    return caption


def make_post_comment(pub: PublicationPublic):
    posts = pub.validated_posts
    if posts is not None:
        comment = "Sources:"
        for post in posts:
            comment = f"{comment}\n- {post.title}({post.source})"
        return comment


def post_on_linkedin(pdf_to_post: str, caption: str, first_comment: str) -> bool:
    try:
        doc_title = f"veille_tech_{get_date_to_show().replace(' - ', '_')}.pdf"
        doc_urn = upload_pdf(pdf_to_post)
        post_urn = publish_post(caption, doc_urn, doc_title)
        post_comment(first_comment, post_urn)
        # input()
        # delete_post(post_urn)
        return True
    except Exception:
        logger.exception("Error when trying To post on linkedin.")
    return False


def update_publication_on_db(publication_id: int, is_posted: bool, caption: str = ""):
    try:
        with get_session() as session:
            statement = select(Publication).where(Publication.id == publication_id)
            publication = session.exec(statement=statement).first()
            if publication is not None:
                if is_posted:
                    publication.accroche = caption
                    publication.status = True
                    publication.posted_at = get_now_datetime_utc_3()
                else:
                    publication.status = False
                    publication.posted_at = get_now_datetime_utc_3()
                session.add(publication)
                session.commit()
    except Exception:
        logger.exception(
            "Error when trying Update the publication after it's posting on linkedin"
        )


def prepare_the_publication(pub: PublicationPublic):
    pdf_name = "content_to_post.pdf"
    pdf_path = Path(pdf_name)

    is_pdf_ready = make_pdf_file(pub, pdf_path)
    caption = make_post_caption(pub)
    comment = make_post_comment(pub)

    if not is_pdf_ready:
        pdf_name = None

    return pdf_name, caption, comment


class PublishException(Exception):
    pass


def publish_the_pdf_on_linkedin(publication_id: int):
    pub = get_publication(publication_id)

    if pub is not None:
        if len(pub.validated_posts) > 0:
            pdf_name, caption, comment = prepare_the_publication(pub)
            if pdf_name is not None and comment is not None:
                is_publication_posted = post_on_linkedin(pdf_name, caption, comment)
                if is_publication_posted:
                    update_publication_on_db(publication_id, True, caption)
                else:
                    raise PublishException(
                        "Something went wrong when trying to publish the content."
                    )
        else:
            update_publication_on_db(publication_id, False)
    else:
        raise PublishException(
            f"This Publication with the id : {publication_id} does not exist on Database."
        )
