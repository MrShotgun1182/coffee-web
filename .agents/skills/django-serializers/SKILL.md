---
name: django-serializers
description: "Implement or review optional Django REST Framework serializers for Coffee House API input validation and output representation."
---

# Serializers

Read [Django Architecture Guide v3](../../../documents/django-architecture-guide-v3.md), §§1, 4–5 and 11.

- Use this layer for DRF endpoints. Put serializers in `apps/<app>/serializers/` and export public serializer classes from `__init__.py`.
- Consume serializers through `from <app> import serializers as <app>_serializers`. Type application-owned methods and helpers.
- Validate API payload shape and field values and use serializers to represent results. Leave domain rules to Services and use-case execution to Actions.
- Pass validated values to the Action via the View. Avoid serializer-driven ORM writes, relationship lookups, and lazy query evaluation while rendering. Have the persistence boundary supply the required data.
- Verify representative invalid payloads, validated values, and the response representation when changing the API boundary.
