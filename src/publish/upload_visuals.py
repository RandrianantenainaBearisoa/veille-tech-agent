import mimetypes
from pathlib import Path

from botocore.client import BaseClient


def upload_image_s3(
    s3_client: BaseClient,
    local_file: str | Path,
    bucket: str,
    object_key: str,
) -> None:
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
