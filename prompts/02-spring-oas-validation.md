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
```

**Prompt file:** [02-spring-oas-validation.pmt](02-spring-oas-validation.pmt)

## Check it yourself

Send `{"dateOfBirth":"1990-02-30"}`. Lenient date parsing is an easy mistake to miss.
