"""Diet and allergen rules. Pure functions with no database access."""

import re
import unicodedata
from collections.abc import Iterable
from functools import lru_cache
from typing import Literal, Protocol

Diet = Literal["veg", "jain", "eggetarian", "nonveg"]

KNOWN_ALLERGENS = ("dairy", "egg", "gluten", "peanut", "shellfish", "soy", "tree_nut")

# Other names for each allergen, in English, Hinglish and Hindi. Plurals are handled in code.
_ALIASES: dict[tuple[str, ...], str] = {
    ("dairy",): (
        "dairy milk lactose cheese butter buttermilk cream curd yogurt yoghurt ghee paneer "
        "whey casein khoya mawa doodh dudh dahi makhan malai lassi raita chaas nondairy दूध "
        "दही पनीर घी मक्खन मलाई छाछ लस्सी मावा खोया क्रीम डेयरी डेरी मिल्क बटर लैक्टोज"
    ),
    ("egg",): (
        "egg eg eggless mayonnaise mayo albumen albumin omelette meringue anda andaa ande अंडा "
        "अंडे अंडों अण्डा अण्डे एग मेयोनीज"
    ),
    ("gluten",): (
        "gluten wheat maida atta suji sooji rava semolina barley rye malt bread celiac "
        "coeliac seitan spelt durum bulgur couscous gehu gehun gehoon गेहूं गेहूँ "
        "गेहू मैदा आटा सूजी रवा जौ ग्लूटेन ग्लूटन ब्रेड"
    ),
    ("peanut",): (
        "peanut groundnut moongfali mungfali moongphali mungphali mungfalli mumfali singdana "
        "shengdana arachis penut मूंगफली मूँगफली मुंगफली मुँगफली मूंगफलियां सिंगदाना पीनट "
        "पीनट्स"
    ),
    ("shellfish",): (
        "shellfish prawn shrimp crab lobster crayfish crustacean clam mussel oyster squid "
        "scallop mollusc mollusk calamari octopus scampi jhinga jheenga kekda kekra झींगा "
        "झींगे झिंगा केकड़ा केकड़े प्रॉन शेलफिश"
    ),
    ("soy",): ("soy soya soybean soyabean tofu edamame miso tempeh soja सोया सोयाबीन टोफू"),
    ("tree_nut",): (
        "treenut cashew cashewnut almond walnut pistachio hazelnut pecan macadamia chestnut "
        "kaju badam akhrot pista kaaju baadam chilgoza mewa meva dryfruit nutella marzipan "
        "praline मेवा मेवे काजू बादाम अखरोट पिस्ता"
    ),
    ("peanut", "tree_nut"): "nut नट नट्स",
    # The dataset has no tag for these. They are listed so that a longer phrase still finds them.
    ("fish",): "fish machli machhli मछली",
    ("shellfish", "fish"): "seafood सीफूड",
    ("sesame",): "sesame til तिल",
    ("mustard",): "mustard sarson सरसों",
    ("coconut",): "coconut nariyal नारियल",
}
# Two words that mean something else together than they do apart.
_PAIRS: dict[str, tuple[str, ...]] = {
    "tree nut": ("tree_nut",), "ट्री नट": ("tree_nut",), "ट्री नट्स": ("tree_nut",),
    "ड्राई फ्रूट": ("tree_nut",), "ड्राई फ्रूट्स": ("tree_nut",), "moong fali": ("peanut",),
    "moong phali": ("peanut",), "mung phali": ("peanut",), "refined flour": ("gluten",),
    "purpose flour": ("gluten",), "egg plant": ("eggplant",), "cashew nut": ("tree_nut",),
    "brazil nut": ("tree_nut",), "pine nut": ("tree_nut",), "macadamia nut": ("tree_nut",),
    "almond butter": ("tree_nut",), "cashew butter": ("tree_nut",), "pea nut": ("peanut",),
    "dry fruit": ("tree_nut",), "ground nut": ("peanut",),
    "shell fish": ("shellfish",), "sea food": ("shellfish", "fish"), "peanut butter": ("peanut",),
    "almond milk": ("tree_nut",), "cashew milk": ("tree_nut",), "soy milk": ("soy",),
    "soya milk": ("soy",), "coconut milk": ("coconut",), "nut butter": ("peanut", "tree_nut"),
}  # fmt: skip


def _words(text: str) -> list[str]:
    """Lower-case words in any script. The usual \\w would cut Hindi words at their vowel signs."""
    text = unicodedata.normalize("NFC", text.lower()).replace("'s", "").replace("\u2019s", "")
    text = re.sub(r"[,;/&+\n]", " and ", text)
    text = re.sub(r"(?<=[a-z]{3})free\b", " free", text)  # "nutfree"
    return "".join(c if unicodedata.category(c)[0] in "LMN" else " " for c in text).split()


_LOOKUP = {w: names for names, words in _ALIASES.items() for w in _words(words)} | _PAIRS
_AND = frozenset("and or aur और या".split())
# Words around an allergy that do not name one, as in "severe allergy to all nuts".
_NOISE = frozenset(
    "a all applicable known koi kuch nahi null se कुछ कोई नहीं एलर्जी से allergen allergens "
    "allergic allergies allergy am any anything avoid contain containing contains free from "
    "have i in intolerance intolerant is mild mixed my na nil no none not nothing of product "
    "products severe some the to very with without".split()
)

# Real foods whose names are one letter away from an allergen.
_NOT_A_TYPO = frozenset("salt batter soda oil मटर".split())

_DIETS: dict[str, Diet] = {
    "veg": "veg", "vegetarian": "veg", "jain": "jain", "egg": "eggetarian",
    "eggetarian": "eggetarian", "nonveg": "nonveg", "nonvegetarian": "nonveg",
}  # fmt: skip


class DishLike(Protocol):
    name: str
    veg_type: str
    jain_friendly: bool
    allergens: list[str]


def normalise_diet(value: str) -> Diet:
    key = re.sub(r"[^a-z]", "", value.lower())
    if key not in _DIETS:
        raise ValueError("diet must be one of: veg, jain, eggetarian, nonveg")
    return _DIETS[key]


def allergens_named(words: str) -> tuple[str, ...]:
    """The allergens for one known word or pair of words, also when written as a plural."""
    for form in (words, words.removesuffix("s"), words.removesuffix("es")):
        if form in _LOOKUP:
            return _LOOKUP[form]
    return ()


def _one_typo_apart(a: str, b: str) -> bool:
    """One letter added, left out or changed, or two neighbours swapped."""
    if len(a) > len(b):
        a, b = b, a
    if len(b) - len(a) > 1:
        return False
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    if len(a) < len(b):
        return a[i:] == b[i + 1 :]
    swapped = a[i : i + 2] == b[i : i + 2][::-1] and a[i + 2 :] == b[i + 2 :]
    return a[i + 1 :] == b[i + 1 :] or swapped


def _sound(word: str) -> str:
    """The same Hindi word has many spellings in Latin letters, such as moongphalli and mungfali."""
    for spelling, plain in (("ph", "f"), ("oo", "u"), ("ee", "i"), ("aa", "a")):
        word = word.replace(spelling, plain)
    return re.sub(r"(.)\1", r"\1", word)


@lru_cache(maxsize=10_000)
def _misspelled(word: str) -> frozenset[str]:
    """The allergens whose name is one typo away from this word."""
    if len(word) < 3 or word in _NOISE or word in _NOT_A_TYPO:
        return frozenset()
    forms = {word, word.removesuffix("s")}
    return frozenset(
        allergen
        for known, names in _LOOKUP.items()
        if len(known) > 2
        and any(
            _one_typo_apart(form, known)
            or (len(form) > 5 and _one_typo_apart(_sound(form), _sound(known)))
            for form in forms
        )
        for allergen in names
    )


def _allergens_in(words: list[str]) -> set[str]:
    hits: set[str] = set()
    guesses: set[str] = set()
    i = 0
    while i < len(words):
        two = words[i : i + 2]
        pair = allergens_named(" ".join(two)) or allergens_named("".join(two))
        if len(two) == 2 and pair:
            hits.update(pair)
            i += 2
            continue
        if named := allergens_named(words[i]):
            hits.update(named)
        else:
            guesses |= _misspelled(words[i])
        if len(two) == 2 and not all(map(allergens_named, two)):  # "shel fish"
            guesses |= _misspelled("".join(two))
        i += 1
    unknown = "_".join(words)[:40]
    # Two Latin letters say nothing, but short Hindi names are real words.
    if not hits and (len(unknown) > 2 or not unknown.isascii()):
        hits.add(unknown)  # also next to a guess, because the guess can be wrong
    return hits | guesses


def normalise_allergens(values: Iterable[str]) -> list[str]:
    """Map names to dataset names. Unknown names are kept, never dropped.

    An assistant may send "peanut allergy", "no milk products" or "मूंगफली" instead of a plain
    name, so every word counts. A misspelled name counts as the allergens it looks like, and the
    word itself is kept as well. If this blocks one dish too many, that is the safe mistake.
    """
    found: set[str] = set()
    for value in values:
        part: list[str] = []
        for word in [*_words(value), "and"]:
            if word not in _AND:
                part.append(word)
                continue
            found.update(_allergens_in([w for w in part if w not in _NOISE]))
            part = []
    return sorted(found)


def unverified_allergens(allergens: Iterable[str]) -> list[str]:
    return sorted(set(allergens) - set(KNOWN_ALLERGENS))


def guessed_allergens(name: str) -> list[str]:
    """What a kept name such as "peenut" was read as. Empty if there is no guess."""
    return sorted(_allergens_in(name.split("_")) - {name})


def matching_allergens(dish: DishLike, allergens: Iterable[str]) -> list[str]:
    """Allergens that rule this dish out.

    The dataset has no tag for some allergens, such as fish. For those we also
    compare the word with the dish name, so "Fish Fry" is still blocked.
    """
    wanted = set(allergens)
    hits = wanted & set(dish.allergens)
    name = dish.name.lower()
    for allergen in unverified_allergens(wanted):
        words = allergen.split("_")
        # In a phrase such as "red chilli", skip words that are too short to mean much.
        if any(w.removesuffix("s") in name for w in words if len(w) > 3 or len(words) == 1):
            hits.add(allergen)
    return sorted(hits)


def base_name(name: str) -> str:
    """The dish itself: "Masala Dosa (Large)" and "Masala Dosa" are two forms of one dish."""
    return name.split(" (")[0].strip()


def diet_allows(diet: str, dish: DishLike) -> bool:
    if diet == "nonveg":
        return True
    if diet == "eggetarian":
        return dish.veg_type in ("veg", "egg")
    if diet == "jain":
        return dish.veg_type == "veg" and dish.jain_friendly
    return dish.veg_type == "veg"
