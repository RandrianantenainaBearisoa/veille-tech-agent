from dotenv import load_dotenv

from src.agent.content_creator_agent import content_creator_graph
from src.agent.state.actu_poster_state import ActuPosterState
from src.data.extract.extract_from_feeds import get_feeds, get_feeds_data
from src.database.upload_post_visual import (
    make_n_upload_visuals_for_the_latest_publication,
)
from src.logging.logging_config import logging
from src.notification.notify import firebase_init_app, send_notification_to_admin
from src.utils.utils import generate_random_str

load_dotenv()

logger = logging.getLogger(__name__)


def run_content_creator_agent() -> bool:
    try:
        # get the feed list from config file
        feeds_urls = get_feeds()
        feeds_data = get_feeds_data(feeds_urls)

        # invoke agent
        init_state: ActuPosterState = {
            "feed_items_base_list": feeds_data,
            "feed_items_relevant_indexes": [],
            "priority_list_validation": False,
            "item_priorization_retry": 0,
            "duplicate_check_retry": 0,
            "duplicate_check_validation": False,
            "feed_items_final_list": [],
            "contents_to_post": [],
            "post_store_validation": False,
        }

        content_creator_graph.invoke(
            init_state,
            config={
                "configurable": {"thread_id": f"content_create_{generate_random_str()}"}
            },
        )

        # Make and upload the visuals
        make_n_upload_visuals_for_the_latest_publication()
        return True
    except Exception:
        logger.exception("An error occured while trying to create content")
    return False


is_content_ok = run_content_creator_agent()

title = "Erreur lors de la création de contenu!"
body = "La phase de création de contenu a rencontré un problème."

if is_content_ok:
    title = "Du nouveau contenu à poster!"
    body = "Vois dans la liste des publications en attente."

firebase_init_app()
send_notification_to_admin(
    title,
    body,
)
