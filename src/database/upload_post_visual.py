import io
import mimetypes
from pathlib import Path

from botocore.client import BaseClient
from PIL import Image
from sqlmodel import Session

from src.agent.node.item_filter import get_last_publication
from src.database.bucket import SUPABASE_S3_BUCKET_NAME, create_supabase_s3_client
from src.database.database import get_session
from src.logging.logging_config import logging
from src.publish.make_visuals import PostVisual, make_visuals
from src.utils.utils import generate_random_str

logger = logging.getLogger(__name__)


def upload_image_s3(
    s3_client: BaseClient,
    local_file: str | Path,
    bucket: str,
    object_key: str,
) -> None:
    try:
        path = Path(local_file)
        mime_type, _ = mimetypes.guess_type(path.name)

        extra_args: dict[str, str] = {}
        if mime_type:
            extra_args["ContentType"] = mime_type

        s3_client.upload_file(
            Filename=str(path),
            Bucket=bucket,
            Key=object_key,
            ExtraArgs=extra_args or None,
        )
    except Exception:
        logger.exception("An error occured while trying to upload a file")


def upload_post_visual(post_visu: PostVisual, s3_client: BaseClient, session: Session):
    try:
        if post_visu["visual"] is not None:
            local_path = f"imgs/{generate_random_str(10)}.png"
            post_visu["visual"].save(local_path)
            remote_path = generate_random_str(15)
            upload_image_s3(s3_client, local_path, SUPABASE_S3_BUCKET_NAME, remote_path)
            post_visu["post"].visual_name = remote_path
            session.add(post_visu["post"])
            session.commit()
            session.refresh(post_visu["post"])
    except Exception:
        logger.exception(
            f"An error occured while trying to upload a visual for: id={post_visu['post'].id}, title:'{post_visu['post'].title}'"
        )


def open_image_from_s3(
    s3_client: BaseClient,
    bucket: str,
    object_key: str,
) -> Image.Image | None:
    try:
        response = s3_client.get_object(Bucket=bucket, Key=object_key)
        image_bytes = response["Body"].read()
        buffer = io.BytesIO(image_bytes)
        with Image.open(buffer) as img:
            img.load()
            return img.copy()
    except Exception:
        logger.exception("Error when trying to open image from supabase S3")


def make_n_upload_visuals_for_the_latest_publication():
    try:
        with get_session() as session:
            pub = get_last_publication(session)
            if pub is not None and pub.visuals_status is False:
                post_with_visuals = make_visuals(pub)
                s3_client = create_supabase_s3_client()
                for item in post_with_visuals:
                    upload_post_visual(item, s3_client, session)
                pub.visuals_status = True
                session.add(pub)
                session.commit()
                session.refresh(pub)
    except Exception:
        logger.exception(
            "Error when trying to make and upload the visuals for the posts"
        )
