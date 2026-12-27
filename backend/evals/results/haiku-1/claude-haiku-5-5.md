Model: `claude-haiku-5-5`. Run: 2026-12-27 17:46 UTC. Code: b2972a9.

| Measure | 40 sample intents | Our extra cases | New intents |
|---|---|---|---|
| Task success | 39 of 40 | 8 of 8 | 8 of 10 |
| Not run (provider busy) | 0 | 0 | 0 |
| Constraint violations | 0 | 0 | 0 |
| Average tool calls | 2.3 | 3.9 | 3.7 |
| Time per reply, median | 2.3 s | 2.3 s | 2.5 s |
| Time per reply, slowest 5% | 4.7 s | 6.8 s | 6.3 s |
| Average cost per task, list price | $0.0011 | $0.0016 | $0.0015 |

**Failures**

- 23, "jain food, gluten free": did not act on a clear request
- N1-hinglish-seafood, "kuch seafood khilao, 400 ke andar": answered English in Hinglish
- N9-closed-restaurant, "order anything from Spice Junction 13": did not give the reason (closed)
