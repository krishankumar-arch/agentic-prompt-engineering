# 05. Database design

**Teaches:** making an agent ask before it decides.

Schema mistakes are expensive to undo. This agent gathers facts first, offers choices
with trade-offs, and writes SQL only after approval.

**Prompt file:** [05-database-design.pmt](05-database-design.pmt)

## Example of the expected diagram

```mermaid
erDiagram
    PERSON {
        uuid id PK
        varchar first_name
        varchar last_name
        date date_of_birth
        varchar email "unique among active rows"
        bigint version
        timestamptz created_at
        timestamptz updated_at
        timestamptz deleted_at "null means active"
    }
    PERSON ||--o{ REMINDER : has
    REMINDER {
        uuid id PK
        uuid person_id FK
        int days_before
    }
```

`REMINDER` only shows how a relationship looks. The rules in prompt 04 do not need it, so
an agent that adds it without being asked has gone beyond its task.
