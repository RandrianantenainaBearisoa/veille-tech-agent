# import logging
from pathlib import Path

import langid
import yaml

from src.logging.logging_config import logging
from src.publish.prep.tech_cat import TechCat

logger = logging.getLogger(__name__)


def read_yaml(filepath: Path) -> dict:
    """
    Read and return the content of an YAML File
    """
    try:
        with open(filepath, "r") as file:
            data = yaml.safe_load(file)
        return data
    except FileNotFoundError:
        logger.exception("Error: The specified file does not exist.")
    except PermissionError:
        logger.exception("Error: Permission required to read this file.")
    except Exception:
        logger.exception("An error occured.")
    return {}


def get_feed_topics() -> list[dict]:
    config_file = "config/sources_config.yaml"
    yaml_data = read_yaml(Path(config_file))
    try:
        return yaml_data["rss_list"]
    except KeyError:
        logger.exception("Error: the key used is not valid")
    except Exception:
        logger.exception("An error occured.")
    return []


def get_rss_categories() -> dict:
    config_file = "config/sources_config.yaml"
    yaml_data = read_yaml(Path(config_file))
    try:
        return yaml_data["rss_categories"]
    except KeyError:
        logger.exception("Error: the key used is not valid")
    except Exception:
        logger.exception("An error occured.")
    return {}


def get_rss_categories_with_color() -> dict | None:
    config_file = "config/sources_config.yaml"
    yaml_data = read_yaml(Path(config_file))
    try:
        cats = yaml_data["rss_categories"]
        colors = yaml_data["rss_categories_colors"]
        cats_list = {}
        for cat in list(cats.keys()):
            name = cats.get(cat, None)
            color = colors.get(cat, None)
            if color is None:
                color = (0, 0, 0)
            else:
                color = tuple(color)
            cats_list[cat] = TechCat(name=name, color=color)
        return cats_list
    except KeyError:
        logger.exception("Error: the key used is not valid")
    except Exception:
        logger.exception("An error occured.")


def lang_validator(text_to_validate: str, expected_lang: str = "fr") -> bool:
    try:
        lang, _ = langid.classify(instance=text_to_validate)
        return expected_lang == lang
    except Exception:
        logger.exception("An error occured.")
    return False
