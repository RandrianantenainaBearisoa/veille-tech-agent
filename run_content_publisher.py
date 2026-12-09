import sys

from src.logging.logging_config import logging
from src.notification.notify import firebase_init_app, send_notification_to_admin
from src.publish.pub_on_linkedin import publish_the_pdf_on_linkedin

logger = logging.getLogger(__name__)


def run_content_publisher() -> bool:
    try:
        publication_id = int(sys.argv[1])
        publish_the_pdf_on_linkedin(publication_id)
        return True
    except IndexError:
        logger.exception("Please pass only the ID of the publication on arguments")
    except ValueError:
        logger.exception("The ID of the publication must be an integer")
    except Exception:
        logger.exception("An error occured")
    return False


title = "Erreur lors de la publication!"
body = "La phase de publication a rencontré un problème."

is_pub_ok = run_content_publisher()

if is_pub_ok:
    title = "Les contenus validés ont été publiés sur Linkedin"
    body = "Succès de la phase de publication, vas sur Linkedin."

firebase_init_app()
send_notification_to_admin(title, body)
