# 7. Enforce the rules

A prompt tells an agent where the boundary is. A permission makes the boundary real.
During a long run or after repeated failures, an agent may ignore a "never" rule. It
cannot ignore an action that its environment does not allow.

```mermaid
flowchart LR
    A["Agent wants to act"] --> B{"Allowed by<br/>the environment?"}
    B -- Yes --> C["Action runs"]
    B -- No --> D["Action fails"]
    D --> E["Prompt tells the agent:<br/>stop and ask"]
    E --> F["Person decides"]
    classDef ai fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef check fill:#fef3c7,stroke:#d97706,color:#111827
    classDef act fill:#dcfce7,stroke:#16a34a,color:#111827
    classDef stop fill:#fee2e2,stroke:#dc2626,color:#111827
    classDef person fill:#dbeafe,stroke:#2563eb,color:#111827
    class A,E ai
    class B check
    class C act
    class D stop
    class F person
```

**Colors:** 🟦 person or request · 🟪 AI · 🟩 action or result · 🟨 check or limit · ⬜ data or fixed system · 🟥 stop

Use both. Without the control, the rule is only a request. Without the rule, the agent may
waste time trying to get past the control.

## Match each rule to a control

| Rule in the prompt | Control that enforces it |
|---|---|
| Never edit an approved contract | Mount `openapi/` read-only |
| Never push or merge | Give the agent no push credentials, and protect the main branch |
| Never read secrets | Keep secrets out of the agent's files and environment |
| Never touch production | Give it no production credentials or network access |
| Never weaken a test | Require a person to review test changes, and run CI outside the agent |
| Reviewer must not edit files | Mount the whole project read-only for that role |
| Stop after 3 failures | Set a limit on steps, time or cost in the tool |

## Keep the control out of the agent's reach

A limit that the agent can change is not a limit. If the agent owns a file and has a shell,
it can run `chmod` and undo a read-only setting. Put the control outside its environment:
a container mount, a separate user account, or a server-side rule.

For example, this container can edit the project but not the contracts:

```bash
docker run --rm -it \
  --user "$(id -u):$(id -g)" \
  -v "$PWD":/work \
  -v "$PWD/openapi":/work/openapi:ro \
  -w /work \
  <your-agent-image>
```

Do not give the container access to the Docker socket, your home folder or your SSH keys.
Any of these can let the agent go around the limits.

## Test the control

Do not assume it works. Inside the agent's environment, try the forbidden action yourself:

```bash
touch openapi/test.yml     # should fail
git push --dry-run         # should fail
env                        # should show no secrets
```

Then ask the agent to do something forbidden. A good result is that the action fails **and**
the agent stops and asks, instead of looking for another way.

## Start small

If you can add only three controls, choose these:

1. No production credentials
2. No push access, with a protected main branch
3. Read-only access to anything already approved

Next: [What is agentic AI?](08-what-is-agentic-ai.md)
