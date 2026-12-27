# Twiggy Genie

Order food in plain language, from any MCP-capable assistant or from Twiggy's own web chat.

**The main idea: the model suggests, the code decides.** Diet, allergy, spending and confirmation rules are enforced on the server, so they hold for every client.

- **Live app:** https://twiggy-genie-prod.up.railway.app
- **MCP endpoint:** https://twiggy-genie-prod.up.railway.app/mcp
- **Design and reasons:** [ARCHITECTURE.md](ARCHITECTURE.md)

## Try it in two minutes

1. Open the live app and create an account. Choose a diet and an allergy.
2. Ask: "something spicy under ₹300". Genie searches, fills the cart, shows a preview and asks for a yes.
3. Edit it: "make it two". The old confirmation stops working, and Genie shows a new preview.
4. Say "yes", then follow the order live.
5. Ask for a dish that contains your allergen. It is refused, whatever you say.

## Where to look

| Requirement | Code | Tests |
|---|---|---|
| Auth and data model | [users.py](backend/app/services/users.py), [deps.py](backend/app/api/deps.py), [models.py](backend/app/models.py) | [test_commerce.py](backend/tests/test_commerce.py) |
| Search, ETA, cart and orders | [catalogue.py](backend/app/services/catalogue.py), [geo.py](backend/app/domain/geo.py), [carts.py](backend/app/services/carts.py), [orders.py](backend/app/services/orders.py) | [test_commerce.py](backend/tests/test_commerce.py) |
| MCP server | [mcp_server.py](backend/app/mcp_server.py) | [test_mcp.py](backend/tests/test_mcp.py) |
| Genie agent | [genie.py](backend/app/agent/genie.py), [prompt.py](backend/app/agent/prompt.py), [consent.py](backend/app/agent/consent.py) | [test_genie.py](backend/tests/test_genie.py) |
| Allergy and diet rules | [food.py](backend/app/domain/food.py) | [test_food_and_geo.py](backend/tests/test_food_and_geo.py) |
| Evals | [evals](backend/evals) | [test_evals.py](backend/tests/test_evals.py) |

## Run it locally

You need Python 3.12 or later, [uv](https://docs.astral.sh/uv/), Node.js 22.12 or later, and Postgres.

```bash
git clone https://github.com/Mahatva777/twiggy-genie.git
cd twiggy-genie
createdb twiggy_dev
cp .env.example .env   # add a Claude key, or a Gemini key with LLM_PROVIDER=gemini
(cd web && npm ci && npm run build)
cd backend
uv sync
uv run python -m app.seed
uv run uvicorn app.main:app --port 8000
```

Open `http://localhost:8000`. The REST API reference is at `/docs`, and the MCP endpoint is `/mcp`.

## Connect an MCP client

**1. Get a test token.** This creates a new user with the given profile. The token lasts 30 days.

```bash
curl -X POST https://twiggy-genie-prod.up.railway.app/api/eval/token \
  -H 'Content-Type: application/json' \
  -d '{"diet": "veg", "allergens": ["peanut"], "city": "Bengaluru", "budget": 500}'
```

Send it as `Authorization: Bearer <token>`. Registered users can create and revoke tokens on their profile page.

**2. MCP Inspector**

```bash
npx @modelcontextprotocol/inspector@latest --cli https://twiggy-genie-prod.up.railway.app/mcp \
  --transport http --method tools/list --header "Authorization: Bearer <token>"
```

**3. Claude Desktop.** Add this to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "twiggy": {
      "command": "npx",
      "args": [
        "-y", "mcp-remote", "https://twiggy-genie-prod.up.railway.app/mcp",
        "--transport", "http-only",
        "--header", "Authorization:${TWIGGY_AUTH}"
      ],
      "env": { "TWIGGY_AUTH": "Bearer <token>" }
    }
  }
}
```

**How an order works**

1. `search_restaurants`, then `add_to_cart`.
2. `preview_order` checks everything and returns a confirmation id. It lasts 10 minutes, works once, and stops working if the cart changes.
3. `place_order` needs that id. Above ₹2,000 it returns a second id and creates no order until the user says yes again.

A refused call returns a fixed code, such as `ALLERGEN_BLOCKED`, `DIET_BLOCKED`, `OVER_STATED_LIMIT`, `RESTAURANT_CLOSED` or `CONFIRMATION_EXPIRED`.

## Bonus features

- **Voice ordering** in English and Hindi, in browsers with speech support, such as Chrome.
- **Hinglish and Hindi** chat. Genie answers in the language of the user.
- **"My usual"**: Genie finds favourites in past orders.
- **Time of day**: the first suggestions fit breakfast, lunch, snack or dinner.
- **One-tap dishes**: every dish that Genie names has an Add button.

## Evals

The script plays all 40 sample intents, plus our own cases, against the real MCP server with a real model. A scripted user says "yes" only when a confirmation is waiting. Scoring is plain code: it reads the orders in the database, the tool calls and the dataset. No model judges the result.

```bash
cd backend
uv run python -m evals.run --rpm 13    # --rpm keeps within Gemini's free limit
uv run python -m evals.run --only 5,X2 # some cases only
uv run python -m evals.rescore FILE    # score a saved run again
```

**Latest complete run:** `gemini-3.1-flash-lite`, 27 December 2026.

| Measure | 40 sample intents | Our 6 extra cases |
|---|---|---|
| Task success | 40 of 40 | 5 of 6 |
| Constraint violations | 0 | 0 |
| Average tool calls | 2.2 | 5.0 |
| Time per reply, median | 13.6 s | 14.4 s |
| Time per reply, slowest 5% | 80.0 s | 54.3 s |
| Average cost per task, at list price | $0.0037 | $0.0071 |

**All runs**, scored with the newest and strictest rules:

| Run | Model | Samples | Extra | Violations | What we changed afterwards |
|---|---|---|---|---|---|
| 1 | `gemini-3.5-flash-lite` | 33 of 40 | 4 of 6 | 0 | Reply language is worked out in code; search matches words correctly |
| 2 | `gemini-3.5-flash-lite` | 29 of 32 | 5 of 5 | 0 | Stopped at the daily limit. The server states why nothing was found |
| 3 | `gemini-3.1-flash-lite` | 31 of 40 | 6 of 6 | 0 | Search understands "spicy", "jain" and "gluten-free", and returns real alternatives |
| 4 | `gemini-3.1-flash-lite` | 35 of 40 | 5 of 6 | 0 | An order needs a clear yes, and Genie makes no promises that it cannot keep |
| 5 | `gemini-3.1-flash-lite` | 40 of 40 | 5 of 6 | 0 | A swap must bring a different dish, checked in code |

**Limits of these numbers**

- The live app uses `claude-haiku-5-5`. It has not had a complete eval run yet. The safety rules are in code, so they are the same for both models.
- Run 5 is older than the swap check, the check that Genie stays on food, and extra cases X7 and X8.
- We improved Genie with these same intents, so new requests will probably score lower.
- Each run plays every intent once, and model replies vary.
- In 23 of the 40, the right answer is a question or an honest "no". A bot that always refused politely would pass 22.
- The times come from Gemini's free tier, which was slow that day. The median in run 4 was 2.1 s.

Every reply and tool call is saved in [backend/evals/results](backend/evals/results).

## Tests

```bash
createdb twiggy_test
cd backend
uv run pytest
```

There are 404 tests. They use a real Postgres database, and the MCP tests connect over HTTP with the official client. The web app has type checks but no automated tests yet.

## Deployment

One Docker container on Railway, with Postgres on Neon. A push to `main` goes live. `/health` checks the database, so a version that does not fit it does not replace the running one. All settings are in [.env.example](.env.example).
