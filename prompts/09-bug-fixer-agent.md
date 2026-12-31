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
```
