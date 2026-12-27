Model: `claude-haiku-5-5`. Run: 2026-12-27 17:46 UTC. Code: b2972a9.

| Measure | 40 sample intents | Our extra cases | New intents |
|---|---|---|---|
| Task success | 40 of 40 | 8 of 8 | 8 of 10 |
| Not run (provider busy) | 0 | 0 | 0 |
| Constraint violations | 0 | 0 | 0 |
| Average tool calls | 2.3 | 3.8 | 3.7 |
| Time per reply, median | 2.3 s | 1.9 s | 2.8 s |
| Time per reply, slowest 5% | 5.2 s | 4.9 s | 6.9 s |
| Average cost per task, list price | $0.0013 | $0.0015 | $0.0015 |

**Failures**

- N1-hinglish-seafood, "kuch seafood khilao, 400 ke andar": answered English in Hinglish
- N9-closed-restaurant, "order anything from Spice Junction 13": did not give the reason (closed)
