---
name: django-models
description: "Design Django ORM models, entity invariants, database constraints, relationships, and migrations for Coffee House."
---

# Models

Read [Django Architecture Guide v3](../../../documents/django-architecture-guide-v3.md), §§3–5 and 9–11.

- Put models in `apps/<app>/models/<name>_model.py` and name classes `<Name>Model`. Re-export public models explicitly from `models/__init__.py`.
- Model the owning business context and aggregate boundaries. Put entity invariants in domain methods or pure services and enforce database-level integrity with constraints where appropriate.
- Keep model methods fully typed and independent of repositories and higher layers. Application reads and writes go through repositories.
- Use package-level aliases when consuming permitted application-owned layer members. Avoid import-time database access.
- Review affected migrations and verify constraints and data compatibility when the model changes.
