"""The real server for the browser test, with a scripted model instead of a paid one.

    uv run python e2e_server.py PORT

Everything else is real: sign-up, the MCP server, the safety rules and the database.
"""

import json
import os
import sys

# Set before the app is imported, so that this can never touch the development database.
os.environ["DATABASE_URL"] = os.environ.get(
    "E2E_DATABASE_URL", "postgresql+psycopg://localhost/twiggy_test_e2e"
)
os.environ["SIM_ACCEPTED_S"] = "3"

import uvicorn

from app.agent.models import Reply, ToolCall
from app.db import get_engine
from app.main import create_app
from app.seed import seed


class ScriptedModel:
    """Searches for a dosa, previews on "order it", and places the order on a yes."""

    provider = "scripted"
    name = "scripted"

    def user_message(self, text):
        return {"role": "user", "text": text}

    def assistant_message(self, text):
        return {"role": "genie", "text": text}

    def tool_message(self, outputs):
        return {"role": "tool", "text": outputs[0].text, "tool": outputs[0].call.name}

    async def stream(self, system, history, tools):
        last = history[-1]
        if last["role"] == "tool":
            text = self._words(last)
            yield text
            yield Reply(message=self.assistant_message(text), text=text)
            return
        said = last["text"].lower().splitlines()[-1]
        if said.startswith("yes"):
            shown = next(m for m in reversed(history) if m.get("tool") == "preview_order")
            call = (
                "place_order",
                {"confirmation_id": json.loads(shown["text"])["confirmation_id"]},
            )
        elif "order" in said:
            call = ("preview_order", {})
        else:
            call = ("search_restaurants", {"query": "dosa"})
        yield Reply(message={"role": "genie"}, calls=[ToolCall("1", *call)])

    @staticmethod
    def _words(result):
        if result["tool"] == "place_order":
            return "Your order is placed."
        if result["tool"] == "preview_order":
            return "Here is your order. Shall I place it?"
        hit = json.loads(result["text"])["results"][0]
        return f"Try the {hit['dishes'][0]['name']} from {hit['restaurant']['name']}."


if __name__ == "__main__":
    assert "test" in get_engine().url.database, "Refusing to use a database not named *test*"
    port = int(sys.argv[1])
    seed()
    app = create_app()
    app.state.model = ScriptedModel()
    app.state.mcp_url = f"http://127.0.0.1:{port}/mcp"
    uvicorn.run(app, port=port, log_level="warning")
