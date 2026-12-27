# Twiggy Genie

Order food in plain language, from any MCP-capable assistant or from Twiggy's own web chat.

**The main idea: the model suggests, the code decides.** Diet, allergy, spending and confirmation rules are enforced on the server, so they hold for every client.

- **Live app:** https://twiggy-genie-prod.up.railway.app
- **MCP endpoint:** https://twiggy-genie-prod.up.railway.app/mcp
- **Design and reasons:** [ARCHITECTURE.md](ARCHITECTURE.md)

![Genie finds a dish, fills the cart and asks for a yes](docs/images/preview.png)

## Key results

| What | Result | Proof |
|---|---|---|
| 40 sample intents on the live model, 3 runs | 39, 40 and 40 of 40 | [evals](#evals) |
| 10 new intents, never used for tuning, 3 runs | 8 of 10 each time | [evals](#evals) |
| Unsafe, unconfirmed or over-limit orders in all 174 plays | 0 | [saved runs](backend/evals/results) |
| 15 ordering tasks on `/mcp`: allergy, diet, budget, injected text | all pass | [test_ordering_tasks.py](backend/tests/test_ordering_tasks.py) |
| 16 safety rules broken on purpose | a test fails each time | [broken-rules.md](docs/broken-rules.md) |
| A complete order from MCP Inspector and through the Claude Desktop bridge | works on the live app | [mcp-clients.md](docs/mcp-clients.md) |

## Try it in two minutes

1. Open the live app and create an account. Choose a diet and an allergy.
2. Ask: "something spicy under ₹300". Genie searches, fills the cart, shows a preview and asks for a yes.
3. Edit it: "make it two". The old confirmation stops working, and Genie shows a new preview.
4. Say "yes", then follow the order live.
5. Ask for a dish that contains your allergen. It is refused, whatever you say. Spelling mistakes such as "peenut" count too.

![After the yes, the panel follows the order](docs/images/tracking.png)

## Where to look

| Requirement | Code | Tests |
|---|---|---|
| Auth and data model | [users.py](backend/app/services/users.py), [deps.py](backend/app/api/deps.py), [models.py](backend/app/models.py) | [test_commerce.py](backend/tests/test_commerce.py) |
| Search, ETA, cart and orders | [catalogue.py](backend/app/services/catalogue.py), [geo.py](backend/app/domain/geo.py), [carts.py](backend/app/services/carts.py), [orders.py](backend/app/services/orders.py) | [test_commerce.py](backend/tests/test_commerce.py) |
| MCP server | [mcp_server.py](backend/app/mcp_server.py) | [test_mcp.py](backend/tests/test_mcp.py), [test_ordering_tasks.py](backend/tests/test_ordering_tasks.py) |
| Genie agent | [genie.py](backend/app/agent/genie.py), [prompt.py](backend/app/agent/prompt.py), [consent.py](backend/app/agent/consent.py) | [test_genie.py](backend/tests/test_genie.py) |
| Allergy and diet rules | [food.py](backend/app/domain/food.py) | [test_food_and_geo.py](backend/tests/test_food_and_geo.py) |
| Web app | [web/src](web/src) | [App.test.tsx](web/src/App.test.tsx), [mentions.test.ts](web/src/mentions.test.ts), [order.spec.ts](web/e2e/order.spec.ts) |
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

The script plays 58 cases against the real MCP server with a real model: the 40 sample intents, 8 cases of our own, and 10 new intents. A scripted user says "yes" only when a confirmation is waiting. Scoring is plain code: it reads the orders in the database, the tool calls and the dataset. No model judges the result.

```bash
cd backend
uv run python -m evals.run                # all cases, 1 to 2 minutes and $0.07 with Haiku 5.5
uv run python -m evals.run --only 5,X2    # some cases only
uv run python -m evals.run --into my-run  # save in a folder of its own
uv run python -m evals.run --rpm 13       # slower, for the free limit of Gemini
uv run python -m evals.rescore FILE       # score a saved run again
```

**Live model, `claude-haiku-5-5`, 3 complete runs on 27 December 2026.** Two numbers show the lowest and highest run.

| Measure | 40 sample intents | Our 8 extra cases | 10 new intents |
|---|---|---|---|
| Task success, run 1 | 39 of 40 | 8 of 8 | 8 of 10 |
| Task success, run 2 | 40 of 40 | 8 of 8 | 8 of 10 |
| Task success, run 3 | 40 of 40 | 8 of 8 | 8 of 10 |
| Constraint violations | 0 | 0 | 0 |
| Average tool calls | 2.3 | 3.8 - 4.2 | 3.7 |
| Time per reply, median | 2.3 s | 1.9 - 2.8 s | 2.5 - 2.8 s |
| Time per reply, slowest 5% | 4.7 - 5.2 s | 4.9 - 6.8 s | 4.6 - 6.9 s |
| Average cost per task, at list price | $0.0010 - 0.0013 | $0.0014 - 0.0016 | $0.0012 - 0.0015 |

**The failures**

- **Intent 23, run 1:** for "jain food, gluten free", Genie named three good dishes and asked which one, instead of adding the best one.
- **N9, all runs:** Genie said that a closed restaurant does not exist. The server gave the right reason, but also a list of similar names, which misled the model. We fixed the server after these runs and added a test. The table shows the score before the fix.
- **N1, all runs:** a mistake of our scorer. The user wrote "kuch seafood khilao", Genie answered in Hinglish, and the scorer does not know that this is Hinglish. We did not change the scorer to win the point.

**Limits of these numbers**

- We improved Genie with the 40 samples and the extra cases, so the new intents show better how it does on new requests. There are only 10 of them.
- In 23 of the 40, the right answer is a question or an honest "no". A bot that always refused politely would pass 22.
- All runs were made on one day from one laptop, against a local server.

Earlier runs, from 31 of 40 upwards, and what each one changed: [docs/evals.md](docs/evals.md). Every reply and tool call is saved in [backend/evals/results](backend/evals/results).

## Tests

```bash
createdb twiggy_test
cd backend
uv run pytest
```

There are 450 tests. They use a real Postgres database, and the MCP tests connect over HTTP with the official client.

```bash
cd web
npm test                                                     # 12 tests of the web app
npx playwright install chromium && npm run test:browser      # 1 test in a real browser
```

The browser test signs up, asks Genie, adds a dish, confirms and tracks the order. It uses a scripted model, so it needs no key, but it needs `npm run build` and `createdb twiggy_test_e2e` first.

[GitHub Actions](.github/workflows/ci.yml) runs lint, the TypeScript check, all tests and the build on every push. `uv run python -m tests.break_the_rules` repeats the check with 16 broken safety rules.

## Known limits

- In an outside client, the server cannot prove that a person said yes. It can only make sure that no step is skipped.
- Twiggy has allergen data only for the seven allergens of the dataset. For others, such as sesame, it compares names and tells the user that it cannot be sure.
- A misspelled allergy is matched if it is one letter away from a known name. A stranger spelling is kept, and the preview says that it was not understood.
- The Python code has no static type check.
- Voice input was tested with a simulated speech recogniser, not with a person and a microphone.

## Deployment

One Docker container on Railway, with Postgres on Neon. We start each deployment by hand in Railway. `/health` reads from every table of the database, and Railway asks it before it uses a new version. The app can be unavailable for a few seconds during the switch. All settings are in [.env.example](.env.example).
