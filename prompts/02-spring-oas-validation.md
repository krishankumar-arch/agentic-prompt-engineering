# 02. Spring service with OAS and validation

**Teaches:** contract-first work and human approval gates.
**Needs:** the service from [prompt 01](01-age-calculator-service.md).

An OAS (OpenAPI Specification) describes an API before the code exists. The agent reviews
the proposed [age-service.yml](../openapi/age-service.yml), you approve it, and then it becomes
the source of truth.

```mermaid
flowchart LR
    A["Review OAS"] --> B["Lint OAS"] --> C{"You approve?"}
    C -- Changes --> A
    C -- Yes --> D["Generate types"] --> E["Add validation"] --> F["Test against OAS"]
    classDef ai fill:#ede9fe,stroke:#7c3aed,color:#111827
    classDef check fill:#fef3c7,stroke:#d97706,color:#111827
    classDef act fill:#dcfce7,stroke:#16a34a,color:#111827
    class A ai
    class B,C,F check
    class D,E act
```

**Colors:** 🟦 person or request · 🟪 AI · 🟩 action or result · 🟨 check or limit · ⬜ data or fixed system · 🟥 stop

**Prompt file:** [02-spring-oas-validation.pmt](02-spring-oas-validation.pmt)

## Check it yourself

Send `{"dateOfBirth":"1990-02-30"}`. Lenient date parsing is an easy mistake to miss.
