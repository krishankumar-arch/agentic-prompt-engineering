# Contributing

Improvements to prompts and guides are welcome.

## Changing a prompt

1. Change one thing at a time.
2. Run the old and new versions on the same cases, as described in
   [Test your prompts](docs/06-testing-prompts-and-cost.md).
3. Add the results, including failures, to [results/RESULTS.md](results/RESULTS.md).
4. Update the matching `.md` guide if the behavior changes.

## What belongs in this repository

| Publish | Keep local |
|---|---|
| Prompts, guides, contracts | Code an agent wrote while running a prompt |
| The empty starter projects, and reviewed code in `examples/` | Code generated from OpenAPI or GraphQL files |
| Results tables | Build output, logs, secrets |

Run prompts on a local branch named `run/<prompt>-<date>` and do not push it.
`.gitignore` blocks build output, but it cannot recognize code written by an agent.

## Never add

Employer code or prompts, internal URLs, credentials, or real personal data.

## Before you open a pull request

```bash
./gradlew build
cd ui && npm ci && npm run build
```
