---
name: django-services
description: "Implement or review business rules, domain operations, eligibility, pricing, invariants, and workflow transitions for Coffee House."
---

# Services

Read [Django Architecture Guide v3](../../../documents/django-architecture-guide-v3.md), §§3–5, 7B and 8–11.

- Put operations in `<action>_<name>_service.py`. Use fully typed PascalCase entry functions with the `Service` suffix and re-export them from the package.
- Enforce domain rules in terms of the owning context's business vocabulary. Prefer pure functions over supplied data when they can express the operation.
- Use an explicit aliased Repository package when domain operations need persistence. Keep ORM queries and lazy relation loading at the persistence boundary.
- Keep services independent of HTTP details and use-case orchestration. Use explicit public interfaces for cross-context dependencies.
- Test business rules, invalid transitions, and edge cases independently of HTTP. Stub repository calls when useful.
