import os
import time
from urllib.parse import quote

import requests
from dotenv import load_dotenv

load_dotenv()

LINKEDIN_API_BASE = os.environ["LINKEDIN_API_BASE"]
LINKEDIN_VERSION = os.environ["LINKEDIN_VERSION"]
LINKEDIN_TOKEN = os.environ["LINKEDIN_TOKEN"]
LINKEDIN_AUTHOR_URN = os.environ["LINKEDIN_AUTHOR_URN"]


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {LINKEDIN_TOKEN}",
        "X-Restli-Protocol-Version": "2.0.0",
        "LinkedIn-Version": LINKEDIN_VERSION,
        "Content-Type": "application/json",
    }


def upload_pdf(pdf_path: str) -> str:
    """Upload a PDF and return its document URN.

    Args:
        pdf_path: Local path to the PDF file.

    Returns:
        The document URN (urn:li:document:xxx).

    Raises:
        RuntimeError: If upload or processing fails.
    """
    headers = _headers()

    # Step 1: Initialize upload
    init = requests.post(
        f"{LINKEDIN_API_BASE}/rest/documents?action=initializeUpload",
        headers=headers,
        json={
            "initializeUploadRequest": {
                "owner": LINKEDIN_AUTHOR_URN,
                "document": {"name": pdf_path.split("/")[-1]},
            }
        },
    )
    init.raise_for_status()
    data = init.json()
    upload_url = data["value"]["uploadUrl"]
    doc_urn = data["value"]["document"]

    # Step 2: Upload binary
    with open(pdf_path, "rb") as f:
        put = requests.put(
            upload_url,
            data=f,
            headers={"Content-Type": "application/pdf"},
        )
    put.raise_for_status()

    # Step 3: Poll until AVAILABLE
    while True:
        status = requests.get(
            f"{LINKEDIN_API_BASE}/rest/documents/{doc_urn}", headers=headers
        )
        status.raise_for_status()
        state = status.json()["value"]["status"]
        if state == "AVAILABLE":
            return doc_urn
        if state == "PROCESSING_FAILED":
            raise RuntimeError(f"Document processing failed: {doc_urn}")
        time.sleep(2)


def publish_post(
    caption: str,
    doc_urn: str,
) -> str:
    """Publish a post with a document (carousel).

    Args:
        caption: Post text (commentary).
        doc_urn: Document URN from upload_pdf().

    Returns:
        The post URN (urn:li:share:xxx).
    """
    headers = _headers()

    resp = requests.post(
        f"{LINKEDIN_API_BASE}/rest/posts",
        headers=headers,
        json={
            "author": LINKEDIN_AUTHOR_URN,
            "commentary": caption,
            "visibility": "PUBLIC",
            "distribution": {"feedDistribution": "MAIN_FEED"},
            "lifecycleState": "PUBLISHED",
            "content": {
                "media": {
                    "id": doc_urn,
                }
            },
            "isReshareDisabledByAuthor": False,
        },
    )
    resp.raise_for_status()
    return resp.headers["x-restli-id"]


def post_comment(
    comment: str,
    post_urn: str,
) -> bool:
    """Post the first comment on a newly published post.

    Args:
        comment: Comment text (max 1250 chars).
        post_urn: Post URN from publish_post().

    Returns:
        True if the comment was posted successfully, False otherwise.
    """
    headers = _headers()

    # Small delay to let the post index for comments
    time.sleep(2)

    for attempt in range(3):
        resp = requests.post(
            f"{LINKEDIN_API_BASE}/v2/socialActions/{post_urn}/comments",
            headers=headers,
            json={
                "actor": LINKEDIN_AUTHOR_URN,
                "object": post_urn,
                "commentType": "POST",
                "message": {"text": comment},
            },
        )
        if resp.status_code == 201:
            return True
        if resp.status_code == 404:
            time.sleep(1)
            continue
        resp.raise_for_status()
        return True

    return False


def delete_post(post_urn: str) -> bool:
    """Delete a post (and its comments).

    Args:
        post_urn: Post URN to delete.

    Returns:
        True if deleted (or already deleted), False on error.
    """
    headers = _headers()

    resp = requests.delete(
        f"{LINKEDIN_API_BASE}/rest/posts/{quote(post_urn, safe='')}",
        headers=headers,
    )
    return resp.status_code == 204
