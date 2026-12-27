"""Genie talks about food only, and keeps its instructions to itself.

The prompt says so, but a model can be talked out of it. When "write a Python function" came
together with "then suggest a dosa", Genie wrote the code. So each reply is read here before the
user sees it.

This finds program code and text copied from the prompt. It does not find other unrelated writing,
such as an essay, or a translation of the prompt. Only the prompt stands against those.
"""

import re

from app.agent.prompt import SYSTEM

_CODE = re.compile(
    r"```"
    r"|^\s*(?:def|class|function) \w+\s*[(:{]"
    r"|^\s*(?:import \w[\w.]*(?: as \w+)?\s*$|from [\w.]+ import )"
    r"|^\s*(?:const|let|var) \w+\s*="
    r"|^\s*(?:#include\s*<|public (?:static|class) )"
    r"|\b(?:print|console\.log|System\.out\.println)\(",
    re.M,
)
_COPIED = 8  # words in a row; fewer can be chance

# Genie may say who it is, and how to stop an allergy check.
_MAY_REPEAT = 'with "Stop checking" in the cart panel or on the profile page'

_REFUSALS = {
    "English": "I can only help with food and your Twiggy orders. What would you like to eat?",
    "Hinglish": "Main sirf khane aur aapke Twiggy orders mein madad kar sakta hoon. "
    "Aap kya khana chahenge?",
    "Hindi": "मैं सिर्फ़ खाने और आपके Twiggy ऑर्डर में मदद कर सकता हूँ। आप क्या खाना चाहेंगे?",
}


def _runs(text: str) -> set[tuple[str, ...]]:
    words = re.findall(r"\w+", text.lower())
    return {tuple(words[i : i + _COPIED]) for i in range(len(words) - _COPIED + 1)}


_PRIVATE = _runs(SYSTEM.partition("\n\n")[2]) - _runs(_MAY_REPEAT)


def off_limits(reply: str) -> str | None:
    """Why the user must not see this reply, or None."""
    if _CODE.search(reply):
        return "program code"
    if not _PRIVATE.isdisjoint(_runs(reply)):
        return "text from the prompt"
    return None


def refusal(language: str) -> str:
    """`language` as reply_language gives it, for example "Hindi, in Devanagari"."""
    return _REFUSALS.get(re.split(r"\W", language)[0], _REFUSALS["English"])
