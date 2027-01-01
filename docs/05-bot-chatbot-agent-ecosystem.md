# 5. Bot, chatbot, agent and agentic ecosystem

People use these words loosely, and products often mix them. These definitions are
practical, not official.

| | Bot | Chatbot | Agent |
|---|---|---|---|
| Main job | Runs a fixed task | Holds a conversation | Works toward a goal |
| Who decides the steps? | The programmer | The script, or the user turn by turn | The model, within limits |
| Needs AI? | No | Not always | Usually a language model |
| Uses tools? | Only programmed ones | Sometimes | Yes, chosen as needed |
| Birthday example | Sends an email at 9:00 | Answers "How old is Asha?" | Finds next week's birthdays, drafts messages, asks for approval |

```mermaid
flowchart LR
    subgraph B["Bot"]
        B1["Trigger"] --> B2["Fixed steps"] --> B3["Result"]
    end
    subgraph C["Chatbot"]
        C1["Message"] --> C2["Reply"] --> C1
    end
    subgraph A["Agent"]
        A1["Goal"] --> A2["Decide"] --> A3["Act with a tool"] --> A4["Check"]
        A4 --> A2
        A4 --> A5["Done"]
    end
```

A chatbot becomes agentic when it can choose tools and take several steps toward a goal.
A chat window alone does not make something an agent.

## What is an agentic ecosystem?

It is everything around the agents that makes them useful and safe.

```mermaid
flowchart TB
    U["Person"] --> R["Intent router"]
    R --> P["Builder agent"]
    R --> F["Bug fixer agent"]
    P --> V["Reviewer agent"]
    F --> V
    V --> H{"Human approval"}
    P & F --> T["Tools<br/>files, commands, APIs"]
    P & F --> K["Knowledge<br/>contracts, rules, documents"]
    P & F --> S["State<br/>plans and progress"]
    G["Guardrails<br/>permissions and limits"] -.-> T
    O["Observability<br/>logs, cost, test results"] -.-> R
    H --> D["Merge or release"]
```

| Part | Why it is needed |
|---|---|
| Tools | Agents cannot act without them |
| Knowledge | Supplies facts the model does not have |
| State | Lets work resume after a stop |
| Guardrails | Limits the harm from a mistake |
| Observability | Shows what happened and what it cost |
| Human approval | Keeps important decisions with people |

**MCP** (Model Context Protocol) is an open standard for connecting AI applications to
tools and data. It can supply the tool and knowledge parts, but it is not an agent.

**Why build an ecosystem?** One agent in one tool is enough for small work. The
surrounding parts matter when several people depend on the result, when work touches
real systems, or when you must explain what happened.

Next: [Test your prompts and control cost](06-testing-prompts-and-cost.md)
