# 03. GraphQL backend for frontend

**Teaches:** designing for a consumer, and limits between systems.
**Needs:** the APIs from prompts [02](02-spring-oas-validation.md) and
[04](04-crud-microservice-oas.md), or stubs made from their contracts.

A BFF (backend for frontend) gives one UI the data shape it needs. It combines other
services and should not own business rules or a database.

```mermaid
sequenceDiagram
    box rgba(59,130,246,0.18) What people see
    participant UI
    end
    box rgba(34,197,94,0.18) What you build
    participant BFF as GraphQL BFF
    end
    box rgba(107,114,128,0.18) Existing services
    participant P as People service
    participant A as Age service
    end
    UI->>BFF: person(id) with age
    BFF->>P: GET /v1/people/{id}
    P-->>BFF: person
    BFF->>A: POST /v1/age-calculations
    A--xBFF: timeout
    BFF-->>UI: person, age null, and an error for age
```

**Colors:** 🟦 person or request · 🟪 AI · 🟩 action or result · 🟨 check or limit · ⬜ data or fixed system · 🟥 stop

**Prompt file:** [03-graphql-bff.pmt](03-graphql-bff.pmt)
