---
name: django-templates
description: "Implement or review Django templates, shared base layout, app-local template namespaces, and static CSS inclusion for Coffee House."
---

# Templates

Read [Django Architecture Guide v3](../../../documents/django-architecture-guide-v3.md), §§1–3, 6, 7F and 9.

- Put shared layouts in `templates/` and app pages under `apps/<app>/templates/<app>/`. Use lowercase snake_case file names and extend the project's `base.html` in app pages.
- Load the compiled Tailwind stylesheet in the base template using Django's static tag and `css/output.css`.
- Keep template logic presentational and consume context prepared by the view. Avoid traversing lazy relationships or triggering ORM queries during rendering.
- Keep language and direction metadata appropriate for each rendered page. Use Tailwind utilities in template paths covered by the frontend build.
- Verify template resolution, rendered content, and static asset loading when runnable.
