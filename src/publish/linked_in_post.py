import os
import time
from urllib.parse import quote

import requests
from dotenv import load_dotenv

load_dotenv()

LINKEDIN_API_BASE = os.environ["LINKEDIN_API_BASE"].strip().rstrip("/")
LINKEDIN_VERSION = os.environ["LINKEDIN_VERSION"].strip()
LINKEDIN_TOKEN = os.environ["LINKEDIN_TOKEN"].strip()
LINKEDIN_AUTHOR_URN = os.environ["LINKEDIN_AUTHOR_URN"].strip()


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {LINKEDIN_TOKEN}",
        "X-Restli-Protocol-Version": "2.0.0",
        "LinkedIn-Version": LINKEDIN_VERSION,
        "Content-Type": "application/json",
    }


def _raise_with_body(resp: requests.Response, step: str) -> None:
    if not resp.ok:
        print(f"[{step}] HTTP {resp.status_code}: {resp.text}")
    resp.raise_for_status()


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
    # encoded_author = quote(LINKEDIN_AUTHOR_URN, safe="")

    # Step 1: Initialize upload
    print("Step 1: Initializing upload...")
    init = requests.post(
        f"{LINKEDIN_API_BASE}/rest/documents?action=initializeUpload",
        headers=headers,
        json={
            "initializeUploadRequest": {
                "owner": LINKEDIN_AUTHOR_URN,
            }
        },
    )
    _raise_with_body(init, "Step 1: initializeUpload")
    data = init.json()
    upload_url = data["value"]["uploadUrl"]
    doc_urn = data["value"]["document"]
    print(f"Step 1: Initialize upload : ok (doc_urn={doc_urn})")

    # Step 2: Upload binary
    print(f"Step 2: Uploading binary from {pdf_path}...")
    with open(pdf_path, "rb") as f:
        put = requests.put(
            upload_url,
            data=f,
            headers={"Content-Type": "application/pdf"},
        )
    _raise_with_body(put, "Step 2: PUT binary")
    print("Step 2: Upload binary : ok")

    # Step 3: Poll until AVAILABLE
    print("Step 3: Polling document status...")
    encoded_doc_urn = quote(doc_urn, safe="")
    while True:
        status = requests.get(
            f"{LINKEDIN_API_BASE}/rest/documents/{encoded_doc_urn}",
            headers=headers,
        )
        _raise_with_body(status, "Step 3: GET document status")
        payload = status.json()
        state = payload.get("status") or payload.get("value", {}).get("status")
        print(f"Step 3: Current state={state}")
        if state == "AVAILABLE":
            print("Step 3: upload poll until available : ok")
            return doc_urn
        if state == "PROCESSING_FAILED":
            print(f"Step 3: Processing failed for {doc_urn}")
            raise RuntimeError(f"Document processing failed: {doc_urn}")
        time.sleep(2)


def publish_post(
    caption: str,
    doc_urn: str,
    doc_title: str = "Carousel.pdf",
) -> str:
    """Publish a post with a document (carousel).

    Args:
        caption: Post text (commentary).
        doc_urn: Document URN from upload_pdf().

    Returns:
        The post URN (urn:li:share:xxx).
    """
    headers = _headers()
    print("Publish post: Sending POST /rest/posts...")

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
                    "title": doc_title,
                    "id": doc_urn,
                }
            },
            "isReshareDisabledByAuthor": False,
        },
    )
    _raise_with_body(resp, "Publish post: POST /rest/posts")
    post_urn = resp.headers.get("x-restli-id") or resp.headers.get("X-RestLi-Id")
    print(f"Publish post: ok (post_urn={post_urn})")
    return post_urn if post_urn is not None else ""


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
    encoded_post_urn = quote(post_urn, safe="")

    # Small delay to let the post index for comments
    print("Post comment: Waiting 2s before commenting...")
    time.sleep(2)

    for attempt in range(1, 4):
        print(f"Post comment: Attempt {attempt}/3...")
        resp = requests.post(
            f"{LINKEDIN_API_BASE}/v2/socialActions/{encoded_post_urn}/comments",
            headers=headers,
            json={
                "actor": LINKEDIN_AUTHOR_URN,
                "object": post_urn,
                "message": {"text": comment},
            },
        )
        if resp.status_code == 201:
            print("Post comment: ok (HTTP 201)")
            return True
        if resp.status_code == 404:
            print("Post comment: Post not indexed yet (HTTP 404), retrying...")
            time.sleep(1)
            continue
        _raise_with_body(resp, f"Post comment: attempt {attempt}")
        return True

    print("Post comment: Failed after 3 attempts")
    return False


def delete_post(post_urn: str) -> bool:
    """Delete a post (and its comments).

    Args:
        post_urn: Post URN to delete.

    Returns:
        True if deleted (or already deleted), False on error.
    """
    headers = _headers()
    encoded_post_urn = quote(post_urn, safe="")
    print(f"Delete post: Deleting {post_urn}...")

    resp = requests.delete(
        f"{LINKEDIN_API_BASE}/rest/posts/{encoded_post_urn}",
        headers=headers,
    )
    if resp.status_code == 204:
        print("Delete post: ok (HTTP 204)")
        return True
    if not resp.ok:
        print(f"[Delete post] HTTP {resp.status_code}: {resp.text}")
    return False
