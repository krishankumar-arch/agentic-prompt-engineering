# 8. What is agentic AI?

**Agentic AI** is a way of designing systems in which one or more AI agents plan and carry
out work toward a **whole business outcome**. Around the agents, the system provides
coordination, shared memory, controlled access to tools, and governance.

An **AI agent** is one worker. **Agentic AI** is the whole organization: the workers, the
manager, the shared records, the tools and the company rules.

| | AI agent | Agentic AI |
|---|---|---|
| What it is | A component | A system design |
| Owns | One task | An end-to-end outcome |
| Example | Find and book a flight | Arrange a business trip, from request to paid expenses |
| Decides | Its own next step | Who does what, in which order, and what happens on failure |
| Memory | Its current task | Shared progress and business knowledge |
| Control | Its own permissions | Identity, approval, budget and audit for every agent |
| Main difficulty | A wrong action | Errors that pass from one agent to another |

**More agents do not make a system more agentic.** One agent with good tools, memory and
controls can be an agentic system. Five scripts that run in a fixed order are not.

## The example: a business trip

An employee writes:

> I have a customer meeting in London on 12 May. Arrange the trip within company policy.

The outcome is more than a ticket. The trip must fit the calendar, follow policy, be
approved, be booked, and appear correctly in the finance system.

## System architecture

```mermaid
flowchart TB
    U["Employee<br/>asks for a trip"] --> O["1. Orchestration<br/>trip coordinator"]
    O <--> F["2. Flight agent"]
    O <--> H["2. Hotel agent"]
    O <--> X["2. Expense agent"]
    M["3. Reasoning<br/>AI models"] -.-> O
    K[("4. Memory<br/>progress and policy")] <--> O
    O --> P{"6. Governance<br/>allowed?"}
    P -- No --> Z["Stop and explain"]
    P -- "Over the limit" --> B["Manager decides"]
    P -- Yes --> T["5. Tools<br/>APIs and MCP servers"]
    B -- Approved --> T
    B -- Rejected --> Z
    T --> E1["Travel booking"]
    T --> E2["Calendar"]
    T --> E3["ERP"]
    classDef person fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef ai fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef act fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef check fill:#fef3c7,stroke:#d97706,color:#111827
    classDef data fill:#e5e7eb,stroke:#6b7280,color:#111827
    classDef stop fill:#fee2e2,stroke:#dc2626,color:#111827
    class U,B person
    class O,F,H,X,M ai
    class T act
    class P check
    class K,E1,E2,E3 data
    class Z stop
```

**Colors:** 🟦 person or request · 🟪 AI · 🟩 action or result · 🟨 check or limit · ⬜ data or fixed system · 🟥 stop

The numbers match the layers below. All the agents use the AI models, although the diagram
shows one line to keep it simple.

Agents never call the existing systems directly. Every action goes through the governance
check and the tools layer, so there is one place to control and record what happens. A
search is allowed at once. A booking may need approval.

## The six layers

| Layer | What it does | In the trip example | If it is missing |
|---|---|---|---|
| **1. Orchestration** | Splits the goal, assigns work, tracks progress, handles retries | The coordinator asks for flights first, because hotel dates depend on them | Work is repeated or done in the wrong order |
| **2. Specialized agents** | Do narrow jobs with only the tools they need | The hotel agent cannot pay expenses | One huge prompt that is hard to test |
| **3. Reasoning** | AI models interpret requests and weigh options | Chooses an earlier flight to protect the meeting | Only fixed rules are possible |
| **4. Memory and context** | Keeps progress and supplies business knowledge | Remembers that the flight is booked, and looks up the hotel limit | Agents forget, or guess the policy |
| **5. Tools and integration** | Gives safe access to other systems | Books travel and writes the cost to the ERP | Agents can talk but not act |
| **6. Governance** | Controls identity, permissions, approval, budget and audit | Sends a $2,400 trip to a manager | Nobody can explain or stop a bad action |

Example technologies: LangGraph, CrewAI and Amazon Bedrock Agents for orchestration;
Claude, Gemini and GPT models for reasoning; vector stores and knowledge graphs for
context; APIs and MCP servers for tools. Many products cover several layers, and you can
build a small system with plain code.

There is no single standard list of layers. This one combines ideas from two published
designs, which also use six parts but name them differently:

- [Unstructured](https://unstructured.io/blog/defining-the-autonomous-enterprise-reasoning-memory-and-the-core-capabilities-of-agentic-ai):
  interaction, orchestration, execution, memory, tooling and integration, governance and
  observability
- [Neo4j](https://neo4j.com/blog/agentic-ai/agentic-architecture/): models, tools, memory,
  agents, orchestration, guardrails

## How the trip runs

```mermaid
sequenceDiagram
    box rgba(59,130,246,0.18) People
    participant U as Employee
    participant B as Manager
    end
    box rgba(139,92,246,0.18) AI
    participant C as Coordinator
    participant F as Flight agent
    participant H as Hotel agent
    end
    box rgba(245,158,11,0.18) Control
    participant G as Governance and tools
    end
    box rgba(107,114,128,0.18) Systems
    participant S as Booking and ERP
    end
    U->>C: London, 12 May, within policy
    C->>F: Find flights that arrive by 11 May
    F-->>C: Best option: $1,500
    C->>H: Find a hotel for those dates
    H-->>C: Best option: $900
    C->>G: Check the $2,400 plan
    G->>B: Above $2,000, approval needed
    B-->>G: Approved
    G->>S: Book flight and hotel
    S-->>C: Hotel booking failed, sold out
    C->>H: Find another hotel, same limits
    H-->>C: New option: $850
    C->>G: Check the change
    G->>S: Book hotel
    S-->>C: Confirmed
    C-->>U: Trip booked: $2,350
```

The sold-out hotel shows the value. A fixed workflow might stop with an error. Here, the
coordinator asks for another option, keeps the flight, and checks the change before acting.
The new total is lower than the approved amount, so no second approval is needed.

The expense agent is not shown. It records the costs in the ERP after the trip is booked.

**Try it yourself:** the [business trip agent](../examples/business-trip-agent/README.md) is
working code for this example.

## When should you use it?

Start with one agent. Add another only for a clear reason, such as different permissions,
independent review, or a prompt that has become too large to work reliably.

| Situation | Use |
|---|---|
| Steps never change | Normal automation |
| One task, and the steps vary | One AI agent |
| Several connected tasks, with different tools and permissions | Agentic AI system |
| Mistakes cannot be undone | Add human approval, whichever you choose |

## Limits to remember

- **Errors spread.** A wrong date from one agent can become a wrong hotel booking. Check
  results when work passes between agents.
- **Cost grows.** Each agent makes its own model calls. Set a budget for the whole outcome.
- **Responsibility stays with people.** Name a person who owns the result.
- **Testing is harder.** Test each agent alone, and then test the whole outcome.

Related: [What is an AI agent?](01-what-is-an-ai-agent.md) and
[Enforce the rules](07-enforce-the-rules.md)
