# 09. Bug fixer agent

**Teaches:** diagnose first, then fix.

Agents often change the first suspicious line. This prompt requires a failing test before
any fix.

**Prompt file:** [09-bug-fixer-agent.pmt](09-bug-fixer-agent.pmt)

```mermaid
flowchart TD
    A["Bug report"] --> B{"Is it specified behavior?"}
    B -- Yes --> C["Explain and stop"]
    B -- No --> D["Write a failing test"]
    D --> E{"Reproduced?"}
    E -- "No, after 3 tries" --> F["Report and ask"]
    E -- Yes --> G["Fix the cause"]
    G --> H["Run all tests"]
    H --> I["Report with evidence"]
    classDef person fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef check fill:#fef3c7,stroke:#d97706,color:#111827
    classDef stop fill:#fee2e2,stroke:#dc2626,color:#111827
    classDef act fill:#dcfce7,stroke:#16a34a,color:#111827
    class A person
    class B,E,H check
    class C,F stop
    class D,G,I act
```

**Colors:** 🟦 person or request · 🟪 AI · 🟩 action or result · 🟨 check or limit · ⬜ data or fixed system · 🟥 stop
