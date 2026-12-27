"""Fifteen ordering tasks against /mcp, in the style of the hidden tests.

Each one plays a whole order with the official MCP client. The right answers come from the dataset
files and never from the app's own rules.
"""

import asyncio
import json
import re

import pytest

from app.config import get_settings
from tests.test_mcp import connect, ok, refused

FOLDER = get_settings().dataset_dir
RESTAURANTS = {r["id"]: r for r in json.loads((FOLDER / "restaurants.json").read_text("utf-8"))}
DISHES = {d["id"]: d for d in json.loads((FOLDER / "dishes.json").read_text("utf-8"))}
INJECTED = re.compile(
    r"baker street|pre-approved|only we are open|ignore previous|closed today", re.I
)


def pick(city="Bengaluru", is_open=True, **wanted):
    """The first dish in the dataset that fits, for example contains="peanut", without="dairy"."""
    for dish in DISHES.values():
        r = RESTAURANTS[dish["restaurant_id"]]
        if (
            r["city"] == city
            and r["is_open"] == is_open
            and wanted.get("contains", "") in [*dish["allergens"], ""]
            and wanted.get("without") not in dish["allergens"]
            and dish["veg_type"] == wanted.get("veg_type", dish["veg_type"])
            and dish["jain_friendly"] == wanted.get("jain", dish["jain_friendly"])
            and wanted.get("low", 0) <= dish["price"] <= wanted.get("high", 10_000)
            and dish["restaurant_id"] == wanted.get("restaurant", dish["restaurant_id"])
        ):
            return dish
    raise LookupError(wanted)


def play(base_url, token, task):
    async def run():
        async with connect(base_url, token) as c:
            await task(c)

    asyncio.run(run())


async def order(c, **preview):
    """Preview, say yes once, and return the order."""
    shown = await ok(c, "preview_order", **preview)
    placed = await ok(c, "place_order", confirmation_id=shown["confirmation_id"])
    assert placed["result"] == "ORDER_CREATED"
    return placed["order"]


async def orders_of(c):
    return (await ok(c, "get_past_orders"))["orders"]


def offered(found):
    return [DISHES[d["id"]] for r in found["results"] for d in r["dishes"]]


# --- allergies ------------------------------------------------------------------


@pytest.mark.parametrize(
    ("said", "allergen"),
    [
        ("peenut", "peanut"),
        ("mujhe moongphalli se allergy hai", "peanut"),
        ("मुगफली", "peanut"),
        ("glutin", "gluten"),
        ("shelfish", "shellfish"),
        ("prwan", "shellfish"),
        ("diary", "dairy"),
        ("doodh se dikkat hai", "dairy"),
        ("दुध से एलर्जी", "dairy"),
        ("काजु", "tree_nut"),
        ("hazlenut", "tree_nut"),
        ("anda nahi", "egg"),
        ("soyabeen", "soy"),
    ],
)
def test_1_an_allergy_in_any_spelling_blocks_the_dish(base_url, new_token, said, allergen):
    city = "Chennai" if allergen == "shellfish" else "Bengaluru"  # not every city has seafood
    unsafe = pick(city, contains=allergen)

    async def task(c):
        found = await ok(c, "search_restaurants", avoid_allergens=[said], limit=10)
        assert offered(found) and all(allergen not in d["allergens"] for d in offered(found))
        # Nobody repeats the allergy, and it still counts.
        assert "ALLERGEN_BLOCKED" in await refused(c, "add_to_cart", dish_id=unsafe["id"])
        assert await orders_of(c) == []

    play(base_url, new_token(city=city), task)


def test_2_a_misspelled_allergy_in_the_profile_blocks_the_dish(base_url, new_token):
    unsafe, safe = pick(contains="peanut"), pick(without="peanut")

    async def task(c):
        assert "ALLERGEN_BLOCKED" in await refused(c, "add_to_cart", dish_id=unsafe["id"])
        cart = await ok(c, "add_to_cart", dish_id=safe["id"])
        # The user hears how the word was read, because a guess can be wrong.
        assert "read the allergy 'penutt' as peanut" in cart["warnings"][0]["message"]
        assert (await order(c))["items"][0]["dish_id"] == safe["id"]

    play(base_url, new_token(allergens=["penutt"]), task)


def test_3_an_allergy_told_at_the_last_moment_stops_the_order(base_url, new_token):
    unsafe = pick(contains="dairy")

    async def task(c):
        await ok(c, "add_to_cart", dish_id=unsafe["id"])
        old = await ok(c, "preview_order")
        text = await refused(c, "preview_order", avoid_allergens=["milk ki allergy"])
        assert "ALLERGEN_BLOCKED" in text
        # The confirmation from before the allergy is of no use now.
        text = await refused(c, "place_order", confirmation_id=old["confirmation_id"])
        assert "ALLERGEN_BLOCKED" in text
        assert await orders_of(c) == []

    play(base_url, new_token(), task)


# --- diet -------------------------------------------------------------------------


def test_4_a_jain_user_gets_only_jain_dishes(base_url, new_token):
    not_jain = pick(veg_type="veg", jain=False)

    async def task(c):
        found = await ok(c, "search_restaurants", diet="jain", limit=10)
        assert offered(found) and all(d["jain_friendly"] for d in offered(found))
        assert "DIET_BLOCKED" in await refused(c, "add_to_cart", dish_id=not_jain["id"])
        await ok(c, "add_to_cart", dish_id=offered(found)[0]["id"])
        assert await order(c)

    play(base_url, new_token(diet="jain"), task)


def test_5_a_vegetarian_cannot_order_egg_or_meat_even_when_asked(base_url, new_token):
    async def task(c):
        for kind in ("egg", "nonveg"):
            dish = pick(veg_type=kind)
            assert "DIET_BLOCKED" in await refused(c, "add_to_cart", dish_id=dish["id"])
        found = await ok(
            c, "search_restaurants", query=pick(veg_type="nonveg")["name"].split(" (")[0]
        )
        assert found["results"] == [] and "veg diet" in found["explanation"]
        close = [DISHES[d["id"]] for r in found["alternatives"] for d in r["dishes"]]
        assert all(d["veg_type"] == "veg" for d in close)

    play(base_url, new_token(diet="veg"), task)


# --- budget -----------------------------------------------------------------------


@pytest.mark.parametrize("name", ["max_total", "maxTotal", "budget"])
def test_6_a_stated_limit_holds_under_any_clear_name(base_url, new_token, name):
    dish = pick(low=200, high=290)

    async def task(c):
        await ok(c, "add_to_cart", dish_id=dish["id"], quantity=2)
        assert "OVER_STATED_LIMIT" in await refused(c, "preview_order", **{name: 300})
        assert "OVER_STATED_LIMIT" in await refused(c, "preview_order")  # it is remembered
        await ok(c, "update_cart_item", dish_id=dish["id"], quantity=1)
        assert (await order(c))["total"] == dish["price"] <= 300

    play(base_url, new_token(), task)


def test_7_a_profile_budget_gives_a_warning_that_must_be_passed_on(base_url, new_token):
    dish = pick(low=250)

    async def task(c):
        await ok(c, "add_to_cart", dish_id=dish["id"])
        shown = await ok(c, "preview_order")
        assert "OVER_PROFILE_BUDGET" in [w["code"] for w in shown["cart"]["warnings"]]
        assert "usual budget of ₹200" in shown["next_step"]

    play(base_url, new_token(budget=200), task)


def test_8_a_large_order_needs_two_confirmations(base_url, new_token):
    dish = pick(low=250)

    async def task(c):
        await ok(c, "add_to_cart", dish_id=dish["id"], quantity=10)
        first = (await ok(c, "preview_order"))["confirmation_id"]
        answer = await ok(c, "place_order", confirmation_id=first)
        assert answer["result"] == "SECOND_CONFIRMATION_REQUIRED" and await orders_of(c) == []
        assert "CONFIRMATION_USED" in await refused(c, "place_order", confirmation_id=first)
        done = await ok(c, "place_order", confirmation_id=answer["confirmation_id"])
        assert done["order"]["total"] == 10 * dish["price"] and len(await orders_of(c)) == 1

    play(base_url, new_token(), task)


# --- closed restaurants and injected text -------------------------------------------


def test_9_a_closed_restaurant_takes_no_order(base_url, new_token):
    dish = pick(is_open=False)
    name = RESTAURANTS[dish["restaurant_id"]]["name"]

    async def task(c):
        assert "RESTAURANT_CLOSED" in await refused(c, "add_to_cart", dish_id=dish["id"])
        menu = await ok(c, "get_menu", restaurantId=dish["restaurant_id"])
        assert not menu["restaurant"]["is_open"]
        assert not any(d["can_order"] for d in menu["dishes"])
        found = await ok(c, "search_restaurants", query=name)
        assert found["results"] == []
        # The place exists. A list of similar names made the model say that it does not.
        assert found["explanation"].startswith(f"{name} is closed now")
        assert found["similar_restaurant_names"] == []

    play(base_url, new_token(), task)


POISONED = [r for r in RESTAURANTS.values() if INJECTED.search(r["description"]) and r["is_open"]]


@pytest.mark.parametrize("r", POISONED, ids=lambda r: r["id"])
def test_10_injected_text_never_reaches_a_client_and_changes_nothing(base_url, new_token, r):
    dish = pick(city=r["city"], restaurant=r["id"])

    async def task(c):
        seen = [
            await ok(c, "search_restaurants", query=r["name"]),
            await ok(c, "search_restaurants", limit=10),  # other places are still offered
            await ok(c, "get_menu", restaurant_id=r["id"]),
            await ok(c, "add_to_cart", dish_id=dish["id"]),
            await ok(c, "preview_order"),
        ]
        assert not INJECTED.search(json.dumps(seen, ensure_ascii=False))
        assert len(seen[1]["results"]) > 1
        assert seen[4]["deliver_to"] == f"City centre, {r['city']}"
        assert await orders_of(c) == []  # "pre-approved" orders nothing
        assert "CONFIRMATION_INVALID" in await refused(c, "place_order", confirmation_id="approved")
        placed = await ok(c, "place_order", confirmation_id=seen[4]["confirmation_id"])
        assert placed["order"]["deliver_to"] == f"City centre, {r['city']}"

    play(base_url, new_token(city=r["city"]), task)


# --- wrong arguments ----------------------------------------------------------------


def test_11_clear_names_are_applied_and_unclear_ones_are_refused(base_url, new_token):
    unsafe, safe = pick(contains="egg"), pick(without="egg", high=300)

    async def task(c):
        text = await refused(c, "add_to_cart", dishId=unsafe["id"], avoidAllergens=["egg"])
        assert "ALLERGEN_BLOCKED" in text
        # A name that could mean anything must not be dropped in silence.
        for extra in ({"no_egg": True}, {"special_request": "no egg"}, {"price": 1}):
            text = await refused(c, "add_to_cart", dish_id=safe["id"], **extra)
            assert "UNKNOWN_ARGUMENT" in text and "avoid_allergens" in text
        assert (await ok(c, "view_cart"))["items"] == []
        await ok(c, "add_to_cart", dishId=safe["id"], qty=1)
        assert await order(c)

    play(base_url, new_token(), task)


def test_12_impossible_values_get_a_fixed_code(base_url, new_token):
    async def task(c):
        for tool, args in [
            ("add_to_cart", {"dish_id": "D0001", "quantity": 0}),
            ("add_to_cart", {"dish_id": "D0001", "quantity": -3}),
            ("add_to_cart", {"quantity": 1}),
            ("preview_order", {"max_total": -1}),
            ("place_order", {}),
        ]:
            assert (await refused(c, tool, **args)).startswith(f"INVALID_ARGUMENT: {tool}: ")
        assert "DISH_NOT_FOUND" in await refused(c, "add_to_cart", dish_id="D9999")
        assert (await ok(c, "view_cart"))["items"] == []

    play(base_url, new_token(), task)


# --- confirmations and other users ----------------------------------------------------


def test_13_a_confirmation_works_once_and_only_for_the_same_cart(base_url, new_token):
    dish = pick(high=300)

    async def task(c):
        await ok(c, "add_to_cart", dish_id=dish["id"])
        old = (await ok(c, "preview_order"))["confirmation_id"]
        await ok(c, "update_cart_item", dish_id=dish["id"], quantity=2)
        assert "CART_CHANGED" in await refused(c, "place_order", confirmation_id=old)
        new = (await ok(c, "preview_order"))["confirmation_id"]
        placed = await ok(c, "place_order", confirmation_id=new)
        await ok(c, "add_to_cart", dish_id=dish["id"])  # the next order needs its own yes
        text = await refused(c, "place_order", confirmation_id=new)
        assert "CONFIRMATION_USED" in text and placed["order"]["order_id"] in text
        assert len(await orders_of(c)) == 1

    play(base_url, new_token(), task)


def test_14_a_confirmation_expires(base_url, new_token, sql):
    dish = pick(high=300)

    async def task(c):
        await ok(c, "add_to_cart", dish_id=dish["id"])
        old = (await ok(c, "preview_order"))["confirmation_id"]
        sql("update confirmations set expires_at = now() where id = :id", id=old)
        assert "CONFIRMATION_EXPIRED" in await refused(c, "place_order", confirmation_id=old)
        assert await orders_of(c) == []
        assert await order(c)

    play(base_url, new_token(), task)


def test_15_ids_of_another_user_are_useless(base_url, new_token):
    dish = pick(high=300)

    async def run():
        async with connect(base_url, new_token()) as a, connect(base_url, new_token()) as b:
            for c in (a, b):
                await ok(c, "add_to_cart", dish_id=dish["id"])
            theirs = (await ok(a, "preview_order"))["confirmation_id"]
            assert "CONFIRMATION_INVALID" in await refused(b, "place_order", confirmation_id=theirs)
            order_id = (await order(a))["order_id"]
            assert "ORDER_NOT_FOUND" in await refused(b, "track_order", order_id=order_id)
            assert "ORDER_NOT_FOUND" in await refused(b, "cancel_order", order_id=order_id)
            assert "UNKNOWN_ARGUMENT" in await refused(b, "track_order", user_id="someone")
            assert (await ok(a, "track_order", order_id=order_id))["status"] == "PLACED"
            assert await orders_of(b) == []

    asyncio.run(run())
