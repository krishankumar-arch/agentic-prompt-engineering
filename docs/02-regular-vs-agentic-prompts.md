# 2. Regular prompts vs agentic prompts

A regular prompt asks for an **answer**. An agentic prompt assigns a **goal** to a model
that can use tools, see the results and decide what to do next.

```mermaid
flowchart TB
    subgraph R["Regular prompt"]
        R1["You ask"] --> R2["Model answers"] --> R3["You check and act"]
    end
    subgraph G["Agentic prompt"]
        G1["You set a goal"] --> G2["Agent decides next step"]
        G2 --> G3["Uses a tool"]
        G3 --> G4["Reads the result"]
        G4 --> G5{"Goal met?"}
        G5 -- No --> G2
        G5 -- Yes --> G6["Reports with evidence"]
    end
```

| | Regular prompt | Agentic prompt |
|---|---|---|
| Purpose | One answer | A finished goal |
| Steps | You control them | The agent chooses within limits |
| Context | You supply it | The agent finds much of it |
| Tools | Usually none | Files, commands, APIs |
| Errors | You notice them | The agent should detect and fix them |
| Main risk | A wrong answer | A wrong **action** |
| Cost | Often one model call | Many calls |

## What an agentic prompt adds

1. **Ownership:** what the agent may and may not change
2. **Permissions:** do freely, ask first, never
3. **Tools:** which to use, and when
4. **Gates:** where a person must approve
5. **Checks:** commands that prove the work
6. **Stop rules:** when to give up and report
7. **Definition of done:** evidence, not opinion

## The same instruction, converted

| Regular | Agentic |
|---|---|
| "Write tests" | "Write tests for each rule, run them, and fix the cause of any failure" |
| "Use the config file" | "Read the config file. If it is missing, stop and ask" |
| "Make it secure" | "Never log dates of birth. Add a test that checks the log output" |

See both versions of a full prompt in
[prompt 01](../prompts/01-age-calculator-service.md).

Next: [Why agentic prompt engineering?](03-why-agentic-prompt-engineering.md)
