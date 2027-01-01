# Agentic Prompt Engineering

A growing collection of prompts that take you from a single question to a small team of
AI agents. The current set builds parts of the same example, a birthday app, so you can see how
one prompt's output becomes the next prompt's input.

> **Status:** these prompts are drafts until a run is recorded in
> [results/RESULTS.md](results/RESULTS.md). Review all generated code before you use it.

## Start here

| Read | You will learn |
|---|---|
| [1. What is an AI agent?](docs/01-what-is-an-ai-agent.md) | How agents differ from chatbots, automation, ERP and Copilot, with a travel example |
| [2. What is prompt engineering?](docs/02-what-is-prompt-engineering.md) | The parts of a good prompt |
| [3. Regular vs agentic prompts](docs/03-regular-vs-agentic-prompts.md) | What changes when a model can act |
| [4. Why agentic prompt engineering?](docs/04-why-agentic-prompt-engineering.md) | Benefits, costs and when not to use it |
| [5. Bot, chatbot, agent, ecosystem](docs/05-bot-chatbot-agent-ecosystem.md) | The terms, and how they fit together |
| [6. Test your prompts and control cost](docs/06-testing-prompts-and-cost.md) | How to know if a prompt really works |
| [7. Enforce the rules](docs/07-enforce-the-rules.md) | Turning "never" rules into real limits |
| [8. What is agentic AI?](docs/08-what-is-agentic-ai.md) | The six-layer architecture, with a business trip example |

## The prompts

| # | Prompt | Skill it teaches | Level |
|---|---|---|---|
| 01 | [Age calculator service](prompts/01-age-calculator-service.md) | Regular vs agentic, side by side | Beginner |
| 02 | [Spring service with OAS and validation](prompts/02-spring-oas-validation.md) | Contract first, approval gate | Beginner |
| 03 | [GraphQL backend for frontend](prompts/03-graphql-bff.md) | Constraints between systems | Intermediate |
| 04 | [CRUD microservice from OAS](prompts/04-crud-microservice-oas.md) | Business rules, multi-phase work | Intermediate |
| 05 | [Database design](prompts/05-database-design.md) | Asking before deciding | Intermediate |
| 06 | [UI from Figma with a BFF](prompts/06-ui-from-figma.md) | Visual input, tool use | Intermediate |
| 07 | [Test writer agent](prompts/07-test-writer-agent.md) | Independent evidence | Advanced |
| 08 | [Code reviewer agent](prompts/08-code-reviewer-agent.md) | Read-only roles | Advanced |
| 09 | [Bug fixer agent](prompts/09-bug-fixer-agent.md) | Diagnose, prove, fix | Advanced |
| 10 | [Intent router](prompts/10-intent-router.md) | Choosing the right agent | Advanced |

## How the example fits together

```mermaid
flowchart LR
    UI["UI from Figma<br/>prompt 06"] --> BFF["GraphQL BFF<br/>prompt 03"]
    BFF --> AGE["Age service<br/>prompts 01 and 02"]
    BFF --> PEOPLE["People CRUD service<br/>prompt 04"]
    PEOPLE --> DB[("Database<br/>prompt 05")]
    classDef person fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef act fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef data fill:#e5e7eb,stroke:#6b7280,color:#111827
    class UI person
    class BFF,AGE,PEOPLE act
    class DB data
```

**Colors:** 🟦 person or request · 🟪 AI · 🟩 action or result · 🟨 check or limit · ⬜ data or fixed system · 🟥 stop

**Suggested build order:** 01 → 02 → 05 → 04 → 03 → 06. Use 07, 08 and 09 on any
service you have built. Finish with the
intent router (10), which connects them.

## Download and build

You need a JDK (21 to 27) and Node.js 22.12 or later.

```bash
git clone <this-repository-url>
cd agentic-prompt-engineering
./gradlew build                        # three Spring Boot services
cd ui && npm ci && npm run build       # frontend
```

On Windows, use `gradlew.bat build`.

This is a **starter structure only**. The services start, but they have no features. You
add those by running the prompts.

| Folder | Contents |
|---|---|
| `prompts/` | A `.pmt` file to give the agent, and a `.md` guide that explains it |
| `shared/` | Rules that every prompt relies on |
| `openapi/` | Proposed API contracts, as `.yml` |
| `services/age-service` | For prompts 01 and 02, port 8081 |
| `services/people-service` | For prompts 04 and 05, port 8082 |
| `services/graphql-bff` | For prompt 03, port 8080 |
| `ui/` | For prompt 06, React and TypeScript, port 5173 |
| `examples/business-trip-agent` | A working agentic AI system in Python and PostgreSQL |
| `docs/` | The learning guides |
| `results/` | Your record of prompt runs |

## Run a working example

[Business trip agent](examples/business-trip-agent/README.md) is a small agentic AI system
that you can run on your computer. It works with a local Ollama model or Claude on Amazon
Bedrock, and has a demo mode that needs no AI.

## How to use a prompt

1. Create a local branch, such as `run/01-age-service`. Keep it on your machine: this
   repository publishes the prompts and starter projects, not the code agents write.
2. Choose a coding agent that can read files, edit files and run commands.
3. Give it [shared/agent-rules.pmt](shared/agent-rules.pmt) as its standing instructions.
4. Give it one `.pmt` file from `prompts/` and fill in every `<placeholder>`.
5. Limit the agent's permissions **in the tool**. Prompt text cannot enforce them.
6. Record what happened in [results/RESULTS.md](results/RESULTS.md).

## Will this build AI and agentic skills?

Yes, if you run the prompts, measure them and improve them. Reading or collecting
prompts teaches much less. The useful evidence of skill is your results log: what
failed, what you changed, and whether the change helped.

These prompts cover design, instructions, tools, verification and review. They do not
teach how to write an agent program with an SDK. That is a good next project.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Never add employer code, internal URLs,
credentials, or real personal data.
