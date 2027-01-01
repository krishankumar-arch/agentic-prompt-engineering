# 08. Code reviewer agent

**Teaches:** a narrow role with read-only access.

Run this in a **new session**. A reviewer that saw the builder's reasoning is more likely
to accept it.

**Prompt file:** [08-code-reviewer-agent.pmt](08-code-reviewer-agent.pmt)

```mermaid
flowchart LR
    B["Builder"] --> D["Change"] --> R["Reviewer<br/>new session, read-only"]
    R -- "Changes required<br/>up to 2 rounds" --> B
    R -- Approve --> H{"Person decides"}
    H --> M["Merge"]
    classDef ai fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef act fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef check fill:#fef3c7,stroke:#d97706,color:#111827
    class B,R ai
    class D,M act
    class H check
```

**Colors:** 🟦 person or request · 🟪 AI · 🟩 action or result · 🟨 check or limit · ⬜ data or fixed system · 🟥 stop

## Test the reviewer

Put a known bug in a branch, such as removing the version check from prompt 04. A reviewer
that misses it is not ready.
