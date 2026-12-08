---
name: django-core
description: "Configure Django project settings, app registration, root URLs, template discovery, and static paths for Coffee House."
---

# Core

Read [Django Architecture Guide v3](../../../documents/django-architecture-guide-v3.md), §§1–2 and 6.

- Keep project settings and root URL configuration in `core/`. Add `BASE_DIR / "apps"` to Python's import path and register project apps by their direct package names.
- Enable app-local template discovery with `APP_DIRS` and add `BASE_DIR / "templates"` for shared templates.
- Configure `STATICFILES_DIRS` to include `BASE_DIR / "static"`, where the frontend build writes its CSS.
- Route to views through their public package interface with explicit aliases. Keep request handling and use-case logic in their respective layers.
- Verify settings with Django's system checks when the app is runnable. Check app discovery, URL resolution, and template and static-file discovery for the affected paths.
