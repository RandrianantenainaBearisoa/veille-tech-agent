import sys

from src.logging.logging_config import logging
from src.publish.pub_on_linkedin import publish_the_pdf_on_linkedin

logger = logging.getLogger(__name__)


try:
    publication_id = int(sys.argv[1])
    publish_the_pdf_on_linkedin(publication_id)
except IndexError:
    logger.exception("Please pass only the ID of the publication on arguments")
except ValueError:
    logger.exception("The ID of the publication must be an integer")
except Exception:
    logger.exception("An error occured")
