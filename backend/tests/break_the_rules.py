"""Break each safety rule on purpose, and show that a test fails each time.

    TEST_DATABASE_URL=... uv run python -m tests.break_the_rules

It works on a copy in a temporary folder, so the real code never changes. The result of the last run
is in docs/broken-rules.md.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# What is broken, the file, the code, and the code that replaces it.
BREAKS = [
    ("Allergens are never matched", "app/domain/food.py",
     "    hits = wanted & set(dish.allergens)", "    hits = set()"),
    ("Misspelled allergies are not recognised", "app/domain/food.py",
     "    return hits | guesses", "    return hits"),
    ("An allergy told in chat is forgotten", "app/services/catalogue.py",
     "    in_cart = cart.extra_allergens if cart else []", "    in_cart = []"),
    ("Every diet allows every dish", "app/domain/food.py",
     '    if diet == "nonveg":', "    if True:"),
    ("Closed restaurants take orders", "app/services/catalogue.py",
     "    if not r.is_open:\n        return Issue(", "    if False:\n        return Issue("),
    ("The stated limit is ignored", "app/services/carts.py",
     "    if cart.max_total is not None and total > cart.max_total:", "    if False:"),
    ("Genie orders without a clear yes", "app/agent/consent.py",
     "    if refuses_consent(message):", "    if False:"),
    ("Genie orders in the same turn as the preview", "app/agent/consent.py",
     "    if issued[confirmation_id] >= turn:", "    if False:"),
    ("A changed price or cart keeps its confirmation", "app/services/orders.py",
     "    if _fingerprint(user, cart) != confirmation.fingerprint:", "    if False:"),
    ("The price is not part of the confirmation", "app/services/orders.py",
     "[i.dish_id, i.quantity, i.dish.price]", "[i.dish_id, i.quantity]"),
    ("A confirmation works twice", "app/services/orders.py",
     "    if confirmation.used_at is not None:", "    if False:"),
    ("A confirmation never expires", "app/services/orders.py",
     "    if confirmation.expires_at <= _now():", "    if False:"),
    ("A confirmation works for another user", "app/services/orders.py",
     ".where(Confirmation.id == confirmation_id.strip(), Confirmation.user_id == user.id)",
     ".where(Confirmation.id == confirmation_id.strip())"),
    ("A large order needs only one yes", "app/services/orders.py",
     "    if view.total > limit and confirmation.stage == 1:", "    if False:"),
    ("Unknown arguments are dropped in silence", "app/mcp_server.py",
     "        if name in known and (unknown := sorted(arguments.keys() - known[name].keys())):",
     "        if name in known and (unknown := []):"),
    ("The raw restaurant description is shown", "app/services/catalogue.py",
     '        summary=f"{r.cuisine} restaurant in {r.city}, rated {r.rating}.",',
     "        summary=r.raw_description,"),
]  # fmt: skip


def first_failure(backend: Path) -> str | None:
    tests = ["tests/test_ordering_tasks.py", "tests/test_food_and_geo.py", "tests/test_genie.py",
             "tests/test_mcp.py", "tests/test_commerce.py"]  # fmt: skip
    command = [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *tests]
    run = subprocess.run(command, cwd=backend, capture_output=True, text=True, env=os.environ)
    if run.returncode == 0:
        return None
    found = re.search(r"^FAILED \S+?::(\w+)", run.stdout, re.M)
    assert found, run.stdout[-2000:]  # a crash of pytest itself proves nothing
    return found[1]


def main(numbers: list[int]) -> int:
    missed = 0
    with tempfile.TemporaryDirectory() as folder:
        backend = Path(folder) / "backend"
        skip = shutil.ignore_patterns(".venv", "__pycache__", "node_modules")
        shutil.copytree(ROOT / "backend", backend, ignore=skip)
        for name in ("twiggy_genie_v1", "web/src", "README.md"):
            source, target = ROOT / name, Path(folder) / name
            copy = shutil.copytree if source.is_dir() else shutil.copy
            copy(source, target)
        for number in numbers:
            rule, name, old, new = BREAKS[number]
            file = backend / name
            code = file.read_text("utf-8")
            assert code.count(old) == 1, f"{rule}: the code to break was not found once"
            file.write_text(code.replace(old, new), "utf-8")
            failed = first_failure(backend)
            file.write_text(code, "utf-8")
            missed += failed is None
            print(f"| {rule} | {f'`{failed}`' if failed else 'NOT NOTICED'} |", flush=True)
    return missed


if __name__ == "__main__":
    chosen = [int(n) for n in sys.argv[1:]] or [*range(len(BREAKS))]
    sys.exit(main(chosen))
