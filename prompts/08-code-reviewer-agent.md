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
```

## Test the reviewer

Put a known bug in a branch, such as removing the version check from prompt 04. A reviewer
that misses it is not ready.
