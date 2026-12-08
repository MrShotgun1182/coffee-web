---
name: django-repositories
description: "Implement or review Django ORM queries, writes, read projections, pagination, eager loading, and row locking for Coffee House."
---

# Repositories

Read [Django Architecture Guide v3](../../../documents/django-architecture-guide-v3.md), §§3–5, 7A and 9–11.

- Group persistence functions by entity or aggregate in `<name>_repository.py`. Use PascalCase entry functions such as `GetAccountRepository` and re-export them from the package.
- Keep application-owned ORM operations here. Access models through `from <app> import models as <app>_models` and keep dependencies pointed toward models.
- Return concrete typed model instances, materialized collections, or read DTOs. Load needed relationships here so callers can consume results without implicit queries.
- Document missing-record behavior, write side effects, and lock requirements. Implement locking queries here and let the calling Action manage transaction scope and lock ordering.
- Keep business decisions in Services or model invariants. Test query semantics, persistence, missing records, and locking against the production database engine where relevant.
