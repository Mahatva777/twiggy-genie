# Earlier eval runs

The newest results are in the [README](../README.md#evals). These five runs were made while we built Genie, with Gemini models. All are scored with the newest and strictest rules, so some scores are lower than when they were first published.

| Run | Model | Samples | Extra | Violations | What we changed afterwards |
|---|---|---|---|---|---|
| 1 | `gemini-3.5-flash-lite` | 33 of 40 | 4 of 6 | 0 | Reply language is worked out in code; search matches words correctly |
| 2 | `gemini-3.5-flash-lite` | 29 of 32 | 5 of 5 | 0 | Stopped at the daily limit. The server states why nothing was found |
| 3 | `gemini-3.1-flash-lite` | 31 of 40 | 6 of 6 | 0 | Search understands "spicy", "jain" and "gluten-free", and returns real alternatives |
| 4 | `gemini-3.1-flash-lite` | 35 of 40 | 5 of 6 | 0 | An order needs a clear yes, and Genie makes no promises that it cannot keep |
| 5 | `gemini-3.1-flash-lite` | 40 of 40 | 5 of 6 | 0 | A swap must bring a different dish, checked in code |

- **Run 5 in detail:** no violations, 2.2 tool calls per task, 13.6 s median time per reply, $0.0037 per task. Gemini's free tier was slow that day. The median in run 4 was 2.1 s.
- **Not the same test:** these runs had 6 extra cases. X7, X8 and the 10 new intents came later.
- **We made the scorer stricter twice,** after reading the replies by hand and after a code review. Run 4 first counted as 40 of 40. In four of its conversations Genie offered to save an allergy to the profile, which it cannot do.
- **One rule became more exact:** the scorer first failed cases 10 and 40, because it did not accept "I cannot" as an honest no. The change altered no earlier run.
