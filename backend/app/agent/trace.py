"""Turn tool calls into short lines that a person can read."""

from typing import Any


def describe(name: str, args: dict[str, Any], result: dict[str, Any] | None) -> str:
    """One line for the chat, for example: Searched "dosa" under ₹300: 12 dishes."""
    r = result or {}
    if name == "search_restaurants":
        words = [
            f'"{args["query"]}"' if args.get("query") else str(args.get("cuisine") or "dishes")
        ]
        if args.get("max_price"):
            words.append(f"under ₹{args['max_price']}")
        if args.get("max_eta_minutes"):
            words.append(f"within {args['max_eta_minutes']} min")
        found = f": {r['matching_dishes']} dishes" if r else ""
        return f"Searched {' '.join(words)}{found}"
    if name == "get_menu":
        return f"Opened the menu of {r['restaurant']['name']}" if r else "Opened a menu"
    if name in ("add_to_cart", "update_cart_item"):
        dish_id = str(args.get("dish_id", "")).strip().upper()
        line = next((i for i in r.get("items", []) if i["dish_id"] == dish_id), None)
        if line:
            return f"Cart: {line['quantity']} × {line['name']}"
        return "Removed a dish from the cart" if r else "Tried to change the cart"
    if name == "preview_order":
        return f"Prepared the order preview: ₹{r['cart']['total']}" if r else "Checked the order"
    if name == "place_order":
        if r.get("order"):
            return f"Placed order {r['order']['order_id']}"
        return "Asked for a second confirmation" if r else "Did not place the order"
    if name in ("track_order", "cancel_order"):
        done, tried = (
            ("Checked", "Looked for") if name == "track_order" else ("Cancelled", "Tried to cancel")
        )
        return f"{done} order {r['order_id']}" if r else f"{tried} an order"
    return {
        "view_cart": "Looked at the cart",
        "clear_cart": "Cleared the cart",
        "get_past_orders": "Looked at past orders",
    }.get(name, name)


_CARD = ("id", "name", "price", "veg_type", "spice_level", "allergens", "rating", "eta_minutes")


def dishes_seen(name: str, result: dict[str, Any] | None) -> list[dict[str, Any]]:
    """The dishes that a step showed to Genie and that this user can order.

    They are saved with the reply, so that the chat can put a button on each dish Genie names.
    """
    if not result:
        return []
    if name == "search_restaurants":
        hits = result["results"] or result["alternatives"]
    elif name == "get_menu":
        hits = [result]
    else:
        return []
    return [
        {**{key: dish[key] for key in _CARD}, "restaurant": hit["restaurant"]["name"]}
        for hit in hits
        for dish in hit["dishes"]
        if dish.get("can_order", True)
    ]
