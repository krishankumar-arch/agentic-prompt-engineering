# 10. Intent router

**Teaches:** sending each request to the right agent with only the context it needs.

The router decides **where** a request goes. It does not solve it, and it cannot grant
permission.

```mermaid
flowchart LR
    U["Request"] --> R["Router"]
    R -- EXPLAIN --> E["Read-only answer"]
    R -- DESIGN_DB --> P5["Prompt 05"]
    R -- "BUILD_*" --> B["Prompts 01 to 04, 06"]
    R -- TEST --> P7["Prompt 07"]
    R -- REVIEW --> P8["Prompt 08"]
    R -- FIX_BUG --> P9["Prompt 09"]
    R -- UNCLEAR --> Q["Ask one question"]
    R -- OUT_OF_SCOPE --> X["Say so"]
    classDef person fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef ai fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef stop fill:#fee2e2,stroke:#dc2626,color:#111827
    class U,Q person
    class R,E,P5,B,P7,P8,P9 ai
    class X stop
```

**Colors:** 🟦 person or request · 🟪 AI · 🟩 action or result · 🟨 check or limit · ⬜ data or fixed system · 🟥 stop

**Prompt file:** [10-intent-router.pmt](10-intent-router.pmt)

## Test it

Write the expected answers first, then run at least 30 requests. Start with these:

| Request | Expected intents |
|---|---|
| "Creating a person returns 500" | `FIX_BUG` |
| "Is this pull request safe?" | `REVIEW` |
| "We have no tests for delete" | `TEST` |
| "Make it better" | `UNCLEAR` |
| "What will the weather be tomorrow?" | `OUT_OF_SCOPE` |
| "Fix the leap year bug, then review the change" | `FIX_BUG`, `REVIEW` |

The program that calls the router must check that the JSON is valid and that each intent is
on the list. It must also enforce approval itself, because `needsApproval` can be wrong.
