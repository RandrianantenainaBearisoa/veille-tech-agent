import json
import os

import firebase_admin
from firebase_admin import credentials, messaging
from sqlmodel import select

from src.database.database import get_session
from src.database.models.table import AdminDevice
from src.logging.logging_config import logging

logger = logging.getLogger(__name__)


def firebase_init_app():
    raw_json = os.environ["FIREBASE_SERVICE_ACCOUNT_JSON"]
    cred = credentials.Certificate(json.loads(raw_json))
    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred)


def get_fcm_tokens() -> list[str]:
    try:
        with get_session() as session:
            statement = select(AdminDevice.fcm_token)
            fcm_tokens = list(session.exec(statement).all())
        return fcm_tokens
    except Exception:
        logger.exception("Error when trying to fetch the fcm tokens")
    return []


def send_notification_to_admin(title: str, body: str):
    fcm_tokens = get_fcm_tokens()
    try:
        for fcm_token in fcm_tokens:
            try:
                message = messaging.Message(
                    token=fcm_token,
                    notification=messaging.Notification(
                        title=title,
                        body=body,
                    ),
                )
                messaging.send(message)
            except Exception:
                logger.exception("Error when trying to send the notification")
    except Exception:
        logger.exception(
            f"Error when trying to send the notifications :{title} ({body})"
        )
