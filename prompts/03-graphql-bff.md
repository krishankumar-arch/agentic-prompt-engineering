# 03. GraphQL backend for frontend

**Teaches:** designing for a consumer, and limits between systems.
**Needs:** the APIs from prompts [02](02-spring-oas-validation.md) and
[04](04-crud-microservice-oas.md), or stubs made from their contracts.

A BFF (backend for frontend) gives one UI the data shape it needs. It combines other
services and should not own business rules or a database.

```mermaid
sequenceDiagram
    participant UI
    participant BFF as GraphQL BFF
    participant P as People service
    participant A as Age service
    UI->>BFF: person(id) with age
    BFF->>P: GET /v1/people/{id}
    P-->>BFF: person
    BFF->>A: POST /v1/age-calculations
    A--xBFF: timeout
    BFF-->>UI: person, age null, and an error for age
```

**Prompt file:** [03-graphql-bff.pmt](03-graphql-bff.pmt)
