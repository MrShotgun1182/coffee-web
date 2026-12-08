---
name: django-views
description: "Implement or review Django function-based views, request validation, authorization, HTTP responses, and rendering for Coffee House."
---

# Views

Read [Django Architecture Guide v3](../../../documents/django-architecture-guide-v3.md), §§3–5, 7D and 8–11.

- Put views in `<name>_view.py`, use typed PascalCase entry functions with the `View` suffix, and export public views from the package.
- Handle request parsing, input validation, HTTP authentication and authorization, and session details at the transport boundary. Use DRF serializers when applicable.
- Call a single Action through the aliased Actions package for the use case. Map the typed result to HTTP status, redirects, JSON, or a template response.
- Supply ready-to-render data. Keep domain decisions, ORM operations, and lazy-loading outside the view.
- Test malformed inputs, authorization, response mapping, and rendering at the HTTP boundary.
