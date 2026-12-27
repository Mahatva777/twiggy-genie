"""A swap must bring a different dish.

The menu has the same dish in several forms, such as "Masala Dosa" and "Masala Dosa (Large)", with
different spice levels. Asked for "something less spicy", the model often picked another form of the
same dish, even when told not to.
"""

import re

from app.domain.food import base_name

_SWAP = re.compile(r"\b(?:swap|replace|switch|exchange|instead|badal\w*)\b|बदल", re.I)
# Here the user may well want another form of the same dish.
_ANOTHER_FORM = re.compile(
    r"\b(?:large|regular|combo|special|size|bigger|smaller|big|small|same dish)\b", re.I
)


def swap_block_reason(
    message: str, dish_id: str, name: str, in_cart: dict[str, str], removed: bool = False
) -> str | None:
    """Why this dish must not be added now, or None. `in_cart` is id and name before the message.

    `removed`: a form of this dish, from the same restaurant, was taken out in this turn. That is a
    swap whatever words the user chose, for example "change it to something milder".
    """
    if not (removed or _SWAP.search(message)):
        return None
    if _ANOTHER_FORM.search(message) or dish_id in in_cart:
        return None
    if base_name(name).lower() not in {base_name(old).lower() for old in in_cart.values()}:
        return None
    return (
        f"SAME_DISH: The user asked for something else, and {name} is only another form of the "
        "dish they want to swap. Add a dish with a different name that fits what they asked for."
    )
