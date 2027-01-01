# 6. Test your prompts and control cost

One good run shows that a prompt **can** work. Repeated runs show whether it works
**reliably**.

## A simple test method

1. Write the expected results before running the prompt.
2. Run it at least 3 times, each in a clean folder.
3. Record the results, including failures.
4. Change **one** thing.
5. Run the same cases again and compare.

```mermaid
flowchart LR
    A["Fixed test cases"] --> B["Run version 1<br/>3 times"]
    A --> C["Run version 2<br/>3 times"]
    B --> D["Compare"]
    C --> D
    D --> E["Keep the better one"]
    classDef data fill:#e5e7eb,stroke:#6b7280,color:#111827
    classDef act fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef check fill:#fef3c7,stroke:#d97706,color:#111827
    class A data
    class B,C,E act
    class D check
```

**Colors:** 🟦 person or request · 🟪 AI · 🟩 action or result · 🟨 check or limit · ⬜ data or fixed system · 🟥 stop

| Measure | Why |
|---|---|
| Acceptance cases passed | Does it work? |
| Human fixes needed | How much work was really saved? |
| Rules broken | Does the agent follow instructions? |
| Tokens or cost per finished task | Is it worth it? |

Use cost per **finished task**. A cheap run that fails four times is not cheap.

## Reduce token use

| Do this | Because |
|---|---|
| Search first, then read only the needed lines | Whole files fill the context |
| Show only failed tests and the first real error | Build logs are long |
| Keep fixed instructions first, changing content last | Helps prompt caching, where supported |
| Use a new session per task, with a progress file | Long history is sent again and again |
| Use formatters and generators for fixed work | Normal code uses no tokens |
| Load only the tools a task needs | Tool descriptions use tokens too |

## Where RAG fits

RAG retrieves relevant pieces of a large document collection. In **agentic RAG**, the
agent also decides what to search for and whether to search again. It helps with large
collections, but each extra search costs tokens. For one small repository, normal file
search is usually enough.

Next: [Enforce the rules](07-enforce-the-rules.md)
