# Architecture

**The model suggests, the code decides.** Every safety rule is in the commerce layer, so it holds for Genie, for Claude Desktop and for any other client.

## 1. Overview

```
 React web app                      Claude Desktop, Inspector, ...
 (chat, storefront, cart)                    |
      |  session cookie                      |  bearer token
      v                                      v
+---------------------- FastAPI, one container ----------------------+
|   /api/*  REST        /api/chat  Genie agent       /mcp  MCP server|
|      |                      |                           |          |
|      |                      +----- MCP over HTTP ------>|          |
|      v                                                  v          |
|   +----------------- Commerce service layer --------------------+  |
|   |  search | cart | preview | orders | guardrails | ETA        |  |
|   +-------------------------------------------------------------+  |
+--------------------------------|-----------------------------------+
                                 v
                          Postgres (Neon)
```

- REST and MCP are thin layers over one service layer, so each rule is written once.
- Genie is an ordinary MCP client of `/mcp`. It has no private shortcut.
- The agent is our own small tool-calling loop, so code can control when an order may be placed.

## 2. Three key questions

### Why does the confirmation id live in code and not in the prompt?

A prompt is a request, and a model can ignore it, forget it or be tricked by injected text. An order costs money, so the proof of consent is a row in the database that the model cannot invent.

`preview_order` creates the id and `place_order` checks it (`app/services/orders.py`). The id:

- is random, belongs to one user, lasts 10 minutes and works once;
- is tied to a fingerprint of the cart, prices and address, so any change makes it invalid;
- is locked while it is used, so two requests at the same time create one order.

`place_order` also repeats every check: diet, allergens, open status and limit. Above ₹2,000 the first id only returns a second id.

Genie adds one more check, because we control its loop (`app/agent/consent.py`). The id must come from an earlier turn, and the user's reply must be a clear yes and nothing else. "Yes, but I am allergic to nuts" does not count.

**Known limit:** in an outside client, the server cannot prove that a person said yes. It can only make sure that no step is skipped.

### How does Genie decide to ask or to act?

The model decides, guided by a short rule in `app/agent/prompt.py`:

- **Act** if the user gives a dish, a cuisine, a taste or a limit. Search, add the best match, preview it, and name up to two alternatives.
- **Ask one question** only if there is nothing to go on ("something nice") or nothing to change ("make it two" with an empty cart).
- **Never ask** for the city, diet, allergies or budget. They are sent with every message.

A wrong guess here is cheap, because a preview orders nothing. So Genie prefers to act. Placing the order is different: a mistake there is expensive, so code decides. The evals check both sides: a vague request must get a question, and a clear request must get an action.

### One eval failure, and what we changed

**Run 3, intent 37:** a Jain user in Bengaluru asked for "jain food, gluten free".

- **What happened:** Genie searched for the word "Jain", got 0 dishes and said that nothing was available. In fact, 133 dishes were suitable.
- **Cause:** search compared words with dish names, and no dish is called "jain".
- **Option not chosen:** a new line in the prompt. It would help only Genie, and other assistants would make the same mistake.
- **Fix, in the server:** words such as "jain" and "spicy" now work as filters, and "gluten-free" as an allergy (`app/domain/words.py`). An empty result now gives the reason and safe alternatives.
- **Result:** in run 4 the same search returned 133 dishes, and the case passed.

## 3. Data model

| Table | Main fields |
|---|---|
| `users` | email, password hash, location, diet, allergens, budget |
| `access_tokens` | user, kind (web, MCP or Genie), token hash, expiry |
| `restaurants`, `dishes` | dataset fields, with the original ids |
| `carts`, `cart_items` | user, restaurant, allergens from chat, stated limit, version, dishes |
| `confirmations` | user, cart fingerprint, total, stage (1 or 2), expiry, used at |
| `orders`, `order_items` | user, price at order time, address, placed at, cancelled at |
| `conversations`, `chat_messages` | user, model history, replies with their tool steps |

- **Isolation:** the user id always comes from the token or cookie, never from a tool argument, and every query is filtered by it.
- **Secrets:** passwords use Argon2, and only hashes of tokens are stored.

## 4. MCP tools

| Tool | Purpose |
|---|---|
| `search_restaurants` | Open restaurants and safe dishes, filtered by cuisine, dish, price, rating, spice and ETA |
| `get_menu` | One menu, with unsafe dishes marked and the reason |
| `add_to_cart`, `update_cart_item`, `clear_cart`, `view_cart` | Cart |
| `preview_order` | Final check; returns the confirmation id |
| `place_order` | Needs a valid confirmation id |
| `track_order`, `cancel_order` | Status and ETA; cancel only before PREPARING |
| `get_past_orders` | History and favourites |

All tools have typed input and output, and errors use fixed codes. A tool never ignores an argument that it does not know: a client that sends `no_nuts` would otherwise believe that the allergy counts. Common other names are applied under the real name, and the rest are refused.

## 5. Guardrails

| Risk | Rule in code |
|---|---|
| Allergen | Blocked at search, add, preview and place. There is no override |
| Diet | Veg, Jain, eggetarian and non-veg rules, checked at the same four points |
| Allergy in other words | "peanut allergy", "kaju", "मूंगफली" and the misspelled "peenut" all work. The preview says how a misspelled name was read. Unknown names are kept and matched with dish names, and the preview says that they cannot be verified |
| Allergy told in chat | Added to the profile rules, also for later orders. Only the person can remove it, in the web app |
| Stated limit ("under ₹300") | No confirmation id above it |
| Profile budget | Warning in the preview, not a block |
| Injected menu text | Raw restaurant descriptions never leave the database layer. Clients get a summary built from trusted fields |
| Closed restaurant or another city | Refused at add, preview and place |
| Work that is not about food | Refused by the prompt. Code also stops replies with program code or copied prompt text (`app/agent/scope.py`) |
| Abuse and cost | Limits on logins, tool calls and Genie messages |

## 6. ETA and order status

- **ETA** = longest prep time in the cart + travel time. Travel is the straight-line distance x 1.3 at 25 km/h.
- **Status** is calculated from the time of the order, so no background worker is needed and a restart loses nothing. For the demo, the full journey takes about 3 minutes.
- The web app receives changes through server-sent events.

## 7. When something fails

- A failed chat turn is not saved. If an order was already placed or cancelled, code finishes the reply, so the user does not order twice.
- After a failed request, a waiting confirmation is dropped. Otherwise a later "yes" could order the old dish.
- A swap must bring a different dish. The menu lists "Kadai Paneer" and "Kadai Paneer (Large)" as two dishes, and in eval runs 4 and 5 (case X5) the model swapped one for the other. No tool result said that they are the same dish. Now every dish has a `base_name`, and a search shows different dishes before other forms of one dish. Genie also checks it in code: if a dish leaves the cart, another form of it cannot replace it in the same turn (`app/agent/swap.py`). X5 passed in all three Haiku runs.

## 8. Decisions

| Decision | Reason | Option not chosen, and what we give up |
|---|---|---|
| Rules in the commerce layer | They hold for every client | Prompt rules, which are quicker to change |
| Genie uses `/mcp` over HTTP | One path to test and secure | Direct function calls, which are faster |
| Own agent loop | Small, and code controls ordering | An agent framework with more built in |
| An order needs a clear yes | The unsafe mistake is an unwanted order | Refusing only a clear "no", with fewer repeat questions |
| Personal bearer tokens | Simple, and works with `mcp-remote` | Full OAuth, which is better for public clients |
| One restaurant per cart | One ETA, one delivery | Mixed carts |
| Distance formula for ETA | Repeatable evals | Live traffic, which is more exact |
| Status from timestamps | No worker, survives restarts | Real restaurant updates |

## 9. What we would do next

1. OAuth for outside clients, and database migrations.
2. More new intents. Ten are too few to give an exact success rate.
3. A static type check for the Python code.
