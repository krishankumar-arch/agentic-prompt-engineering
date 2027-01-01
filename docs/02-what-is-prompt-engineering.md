# 2. What is prompt engineering?

Prompt engineering is designing what a model reads so that it does a task reliably.
It is closer to writing a clear specification than to finding magic words.

## The parts of a good prompt

| Part | Question it answers | Example |
|---|---|---|
| Role | What is the model responsible for? | "You own the age service" |
| Goal | What result is needed? | "Return the age and next birthday" |
| Context | What must it know? | Java version, existing code |
| Rules | What must be true? | "Reject a future date with 400" |
| Examples | What does correct look like? | Input and expected output |
| Output | What form should the answer take? | "JSON only" |
| Check | How is success proven? | "All listed cases pass as tests" |

You rarely need all seven. A small question may need only a goal.

```mermaid
flowchart LR
    A["Write the prompt"] --> B["Run it on test cases"]
    B --> C{"Good enough?"}
    C -- No --> D["Find why it failed"]
    D --> E["Change one thing"]
    E --> B
    C -- Yes --> F["Save it with its results"]
    classDef person fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef act fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef check fill:#fef3c7,stroke:#d97706,color:#111827
    class A,D,E person
    class B,F act
    class C check
```

**Colors:** 🟦 person or request · 🟪 AI · 🟩 action or result · 🟨 check or limit · ⬜ data or fixed system · 🟥 stop

## Weak and strong

**Weak**

> Create a professional service that calculates age.

**Strong**

> Create an endpoint that accepts a date of birth and returns the age in years, months
> and days. Reject a future date with status 400. For someone born on 29 February,
> use 1 March as the birthday in non-leap years.

The second is better because it settles the cases where two developers would disagree.
Words such as "professional" and "production-ready" settle nothing.

## Common techniques

| Technique | Use it when |
|---|---|
| Zero-shot: instructions only | The task is common and clear |
| Few-shot: add examples | The format or judgment is hard to describe |
| Chaining: split into stages | Each stage can be checked separately |
| Structured output: a fixed schema | Another program reads the answer |

Next: [Regular vs agentic prompts](03-regular-vs-agentic-prompts.md)
