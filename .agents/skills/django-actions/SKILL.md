---
name: django-actions
description: "Implement or review Django use-case orchestration, typed results, multi-step transactions, and service coordination for Coffee House."
---

# Actions

Read [Django Architecture Guide v3](../../../documents/django-architecture-guide-v3.md), §§3–5, 7C and 8–11.

- Put a use case in `<operation>_<name>_action.py` and expose a fully typed PascalCase entry function with the `Action` suffix through the package.
- Coordinate Services and Repositories through explicit package aliases. A read-only Action may call a Repository directly for a use case with no domain rules.
- Keep reusable Actions transport-independent. Pass validated values in and return typed results, using a dataclass or TypedDict when appropriate.
- Own `transaction.atomic()` boundaries and lock ordering for multi-step writes. Delegate row-locking queries and persistence to Repositories and business decisions to Services or model invariants.
- Test sequencing, rollback, error propagation, and concurrency as appropriate.
