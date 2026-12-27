# Orders from real MCP clients

Both were made on the live app on 27 December 2026, with new test users.

## MCP Inspector

Repeat it with `sh docs/order_with_inspector.sh`. The script calls the Inspector command line once for each step.

```
search_restaurants  13 dishes, first: Masala Dosa (Large)
add_to_cart         total ₹272
preview_order       deliver to City centre, Bengaluru, confirmation id received
place_order         ORDER_CREATED TWA5CE2089
place_order again   CONFIRMATION_USED: This confirmation id has already been used. It created order TWA5CE2089, so do not order again.
track_order         PLACED, about 19 minutes
```

The second `place_order` with the same id shows that a confirmation works once.

## Claude Desktop

Claude Desktop starts the command in `claude_desktop_config.json` and talks to it. We took that command from the README, started it in the same way with the official MCP client, and ordered through it:

```
11 tools
search 13 Masala Dosa (Large)
add 272
preview City centre, Bengaluru
place ORDER_CREATED TWC8E15EC1
track PLACED
```

This proves the configuration and the `mcp-remote` bridge. The order was not made in the Claude Desktop window itself.
