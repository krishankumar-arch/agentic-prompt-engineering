# Results log

Add one row per run, including failures.

| Date | Prompt | Version | Agent and model | Cases passed | Human fixes | Cost | What failed |
|---|---|---|---|---|---|---|---|
| 2026-12-31 | Business trip agent | 1 | Ollama, qwen3:8b | Booked correctly. Sold-out hotel not tested | 0 | 9 calls, 8,744 tokens | Hotel agent searched twice |
| 2026-12-31 | Business trip agent | 1 | Ollama, qwen3:8b | Booked correctly after the first hotel sold out | 0 | 15 calls, 19,535 tokens, 4 min 10 s | Flight and hotel agents searched twice, 3 extra calls |
| 2026-12-31 | Business trip agent | 2 | Ollama, qwen3:8b | **Failed:** INCOMPLETE, flight booked without a hotel | Trip not finished | 24 calls, 42,241 tokens, 9 min 37 s | Agents said nothing was suitable although options existed |
| 2026-12-31 | Business trip agent | 2 | Ollama, qwen3:8b | Booked correctly after the first hotel sold out | 0 | 14 calls, 17,099 tokens, 4 min 7 s | Hotel agent still tried to search twice |
| 2026-12-31 | Business trip agent | 3 | Ollama, qwen3:8b | Booked correctly after the first hotel sold out | 0 | 9 calls, 11,952 tokens, 5 min 33 s | Nothing. Slower than earlier runs, but the time includes waiting for answers |
| 2026-12-31 | Business trip agent | 3 | Ollama, qwen3:8b | Booked correctly after the first hotel sold out | 0 | 9 calls, 12,124 tokens, 145 s model time | Nothing |
| 2026-12-31 | Business trip agent | 3 | Ollama, qwen3:8b | Booked correctly after the first hotel sold out | 0 | 9 calls, 11,008 tokens, 124 s model time | Nothing |

## Change notes

For each prompt change, write three lines:

- **Changed:**
- **Expected:**
- **Actual:**

### Business trip agent, version 2

- **Changed:** the code stops offering the search tool after one use. Version 1 only asked for
  this in the prompt, and the model ignored it.
- **Expected:** 12 calls instead of 15 for the sold-out case.
- **Actual:** not reliable. One of two runs failed after 24 calls, and the other booked the trip
  with 14 calls. The agents still tried to search twice. The cause of the failure is not
  confirmed.

### Business trip agent, version 3

- **Changed:** code now does the search, because it is always the same step. The flight and
  hotel agents receive valid options and only choose one.
- **Expected:** 9 calls for the sold-out case.
- **Actual:** 9 calls and no repeated steps in 3 of 3 runs. All three used the same
  request, so other requests still need testing.
