# Business trip agent

Working code for the example in [What is agentic AI?](../../docs/08-what-is-agentic-ai.md).
You write one sentence. Three AI agents plan the trip, code checks company policy, a manager
approves the cost, and PostgreSQL stores the result.

All flights, hotels and people are invented. Nothing real is booked or paid.

```mermaid
flowchart TB
    U["Employee<br/>__main__.py"] --> I["Intake agent<br/>request to exact goal"]
    I --> O["Coordinator agent<br/>coordinator.py"]
    O <--> F["Flight agent"]
    O <--> H["Hotel agent"]
    O --> G{"Policy check<br/>governance.py"}
    G -- "Not allowed" --> O
    G -- "Over $2,000" --> M["Manager decides"]
    G -- Allowed --> B["Book in PostgreSQL<br/>db.py"]
    M -- Approved --> B
    B -- "Hotel sold out" --> O
    B --> E["Save expense and calendar<br/>plain code"]
    classDef person fill:#dbeafe,stroke:#2563eb,color:#111827
    classDef ai fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef act fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef check fill:#fef3c7,stroke:#d97706,color:#111827
    class U,M person
    class I,O,F,H ai
    class B,E act
    class G check
```

**Colors:** 🟦 person or request · 🟪 AI · 🟩 action or result · 🟨 check or limit

## What you need

| Tool | Why | Needed? |
|---|---|---|
| Python 3.11 or later | Runs the agents | Yes |
| Docker Desktop, or your own PostgreSQL | Stores the data | Yes |
| [Ollama](https://ollama.com) | Runs an AI model on your computer | For `ollama` |
| AWS account and AWS CLI | Runs Claude on Amazon Bedrock | For `bedrock` |

## 1. Start without AI

Demo mode follows fixed rules. Use it first, to prove that everything else works.

```bash
cd examples/business-trip-agent
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env

docker compose up -d --wait        # start PostgreSQL
python -m trip_agent reset         # create the tables and sample data
python -m trip_agent check
python -m trip_agent run
```

Answer `y` to both questions. The first hotel looks available but is sold out, so you will
see the system find another one:

```text
Trip 1: BOOKED
  FLIGHT  FL-200  $1,500.00
  HOTEL   HT-30  $850.00
  TOTAL   $2,350.00
```

`reset` deletes all saved trips. Run it before each new trial, so that the sold-out hotel is
listed again.

## 2. Use a local model with Ollama

```bash
ollama pull qwen3:8b
python -m trip_agent --model ollama check
python -m trip_agent reset
python -m trip_agent --model ollama run
```

If Ollama is not running, open the app or run `ollama serve`. The model is a 5.2 GB download.
As a rough guide, use `qwen3:8b` with 16 GB of memory and `qwen3:14b` with 24 GB or more. Set
`OLLAMA_MODEL` in `.env` to change it. The model must support tools.

## 3. Use Claude on Amazon Bedrock

1. Sign in with the AWS CLI, for example with `aws sso login` or `aws login`.
2. In the Amazon Bedrock console, check that you can use Claude Sonnet 5.6 in your region.
3. Your AWS identity needs the `bedrock:InvokeModel` permission for the model and its
   inference profile.

```bash
python -m trip_agent --model bedrock check
python -m trip_agent reset
python -m trip_agent --model bedrock run
```

Each run costs money. The program prints the tokens used, and `MAX_MODEL_CALLS` stops a trip
that uses too many calls. Never put AWS keys in this repository.

## Which model should you choose?

| | Ollama | Claude on Bedrock |
|---|---|---|
| Cost | Free after the download | Pay per token |
| Data | Stays on your computer | Sent to your AWS account's Bedrock service |
| Speed | Depends on your computer | Usually faster than a laptop |
| Following several steps | Small models make more mistakes | Stronger |
| Best for | Learning and private experiments | Harder requests, and comparing quality |

Start with Ollama. Then run the same request on Bedrock and compare the number of calls,
errors and results.

## Try these

```bash
python -m trip_agent run "I need to be in London for a customer next May"    # date missing
python -m trip_agent run "Book me a trip to Paris on 3 June"                 # not available
python -m trip_agent show 1                                                  # every step
```

Use `--model ollama` or `--model bedrock` with the first two. Demo mode ignores your text.
Also try answering `n` to the manager question. Nothing should be booked.

## How the code matches the six layers

| Layer | File | Main idea |
|---|---|---|
| 1. Orchestration | `coordinator.py` | The coordinator agent chooses the order of work |
| 2. Specialized agents | `agent.py`, `prompts/*.pmt` | One loop, with a different prompt and tools for each agent |
| 3. Reasoning | `models.py` | One interface for demo, Ollama and Bedrock |
| 4. Memory | `db.py`, tables `trips`, `bookings`, `policy` | Progress is saved outside the model |
| 5. Tools | `coordinator.py`, `db.py` | The model never writes SQL |
| 6. Governance | `governance.py`, tables `approvals`, `audit_log` | Rules are code, so a prompt cannot skip them |

There is no expense agent. Saving an expense is always the same step, so plain code does it.

## Why it is safe when the model is wrong

- Code does the searching. An agent can choose only from the options it receives.
- Every plan is checked again against the policy, with prices from the database.
- A manager's approval covers the same cost or less, never more.
- The database allows one flight and one hotel per trip, and never sells a seat twice.
- A trip stops after three errors by one agent, or when the model-call budget is used.

## Run the tests

```bash
pytest
```

The tests need PostgreSQL but no AI. They use a separate database that is deleted afterward.

## Before real use

This is a learning project. A real system also needs separate sign-in for the employee and
the manager (here, both answer in the same terminal), real travel and payment services, a
way to cancel bookings, and recovery if the program stops halfway through a trip.
