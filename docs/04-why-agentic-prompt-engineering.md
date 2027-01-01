# 4. Why agentic prompt engineering?

When a model can act, unclear instructions become unclear **actions**. The agent uses its
instructions at every step, so one vague rule can cause many mistakes.

## Benefits

- **Less manual work between steps.** The agent runs the build and reads the errors.
- **Earlier error detection.** Each part is checked before the next one starts.
- **Traceable results.** Rules can be linked to code and tests.
- **Reuse.** Shared rules stay the same while the task changes.

## Costs

- More model calls, so more tokens and time
- More setup: tools, permissions and tests
- Greater harm if a permission is too broad

## Choose the simplest thing that works

```mermaid
flowchart TD
    A["New task"] --> B{"Can normal code do it<br/>with fixed rules?"}
    B -- Yes --> C["Write a script"]
    B -- No --> D{"Is one answer enough?"}
    D -- Yes --> E["Regular prompt"]
    D -- No --> F{"Are the steps known<br/>in advance?"}
    F -- Yes --> G["Prompt chain or workflow"]
    F -- No --> H{"Can results be checked<br/>and mistakes undone?"}
    H -- Yes --> I["Single agent"]
    H -- No --> J["Keep a person in control"]
    I --> K{"Does one agent struggle<br/>or need independent review?"}
    K -- Yes --> L["Add a second agent"]
    K -- No --> M["Stay with one agent"]
    classDef person fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef check fill:#fef3c7,stroke:#d97706,color:#111827
    classDef data fill:#e5e7eb,stroke:#6b7280,color:#111827
    classDef ai fill:#ede9fe,stroke:#7c3aed,color:#111827
    class A,J person
    class B,D,F,H,K check
    class C data
    class E,G,I,L,M ai
```

**Colors:** 🟦 person or request · 🟪 AI · 🟩 action or result · 🟨 check or limit · ⬜ data or fixed system · 🟥 stop

Start with one agent. Add another for a specific reason, such as independent review,
different permissions, or work that can truly run in parallel.

## What prompts cannot do

"Never delete production data" is a request. Removing the delete permission is a control.
Use both, and rely on the control.

Next: [Bot, chatbot, agent, ecosystem](05-bot-chatbot-agent-ecosystem.md)
