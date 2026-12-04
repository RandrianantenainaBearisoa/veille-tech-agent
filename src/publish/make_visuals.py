from typing import TypedDict

from PIL import Image, ImageDraw

from src.database.models.table import Post, Publication
from src.publish.prep.add_badges import add_category, add_date_on_top
from src.publish.prep.add_content import add_actu_title, add_paragraph, add_sub_title
from src.publish.prep.add_decos import add_decorations, get_icons
from src.publish.prep.values import TEMPLATE_PATH
from src.utils.helpers import get_rss_categories_with_color
from src.utils.utils import get_random_int_list

CATEGORIES = get_rss_categories_with_color()


def get_default_deco_list() -> list[str]:
    default_decos = [
        "rss",
        "robot",
        "programming",
        "Python",
        "C",
        "C++",
        "Java",
        "JavaScript",
        "TypeScript",
        "C#",
        "Go",
        "Rust",
        "Ruby",
        "PHP",
        "Swift",
        "Kotlin",
        "R",
        "Lua",
        "Haskell",
        "Bash",
        "SQL",
        "Fortran",
        "COBOL",
        "Perl",
        "Scala",
        "Dart",
        "Elixir",
        "Clojure",
        "F#",
        "Objective-C",
        "MATLAB",
        "VBA",
        "Assembly",
    ]
    rand_ints = get_random_int_list(0, len(default_decos) - 1, 5)
    return [default_decos[i] for i in rand_ints]


def make_a_visual(
    post: Post, previous_decos: list[Image.Image]
) -> tuple[Image.Image, bool]:
    im = Image.open(TEMPLATE_PATH)
    decorations = post.icon_suggestions
    if decorations is None:
        decorations = get_default_deco_list()

    # get the decorations
    decorations_icons = get_icons(decorations)
    previous_decos.extend(decorations_icons)

    if len(decorations_icons) > 0:
        deco_to_add = decorations_icons
    else:
        deco_to_add = previous_decos

    add_decorations(im, deco_to_add, 130, 170)
    add_decorations(im, deco_to_add, 850, 950)

    draw = ImageDraw.Draw(im)

    is_date_added = add_date_on_top(draw)
    is_title_added = add_actu_title(draw, post.title)
    is_sub_title_added = add_sub_title(draw, post.subtitle)
    is_paragraph_added = add_paragraph(draw, post.content)

    selected_categories = []
    if post.categories is not None:
        selected_categories = [cat.code for cat in post.categories]

    occupied_width = 0
    added_cats = []
    if CATEGORIES is not None:
        for cat_key in selected_categories:
            cat = CATEGORIES[cat_key]
            im_backup = im.copy()
            new_occupied = add_category(draw, cat, (100 + occupied_width, 250))
            added_cats.append(new_occupied)
            if new_occupied is not None:
                occupied_width += new_occupied
            else:
                im = im_backup
                draw = ImageDraw.Draw(im)

    are_cats_valid = any(added_cat is not None for added_cat in added_cats)

    return (
        im,
        is_date_added
        and is_title_added
        and is_sub_title_added
        and is_paragraph_added
        and are_cats_valid,
    )


class PostVisual(TypedDict):
    post: Post
    visual: Image.Image | None


def make_visuals(pub: Publication) -> list[PostVisual]:
    post_images: list[PostVisual] = []
    previous_deco: list[Image.Image] = []
    post_list = pub.posts
    if post_list is not None and len(post_list) > 0:
        for post in post_list:
            img, is_im_valid = make_a_visual(post, previous_deco)
            post_images.append(
                PostVisual(post=post, visual=img if is_im_valid else None)
            )
        return post_images
    return []
