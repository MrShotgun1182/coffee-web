---
name: django-frontend
description: "Configure or review the independent Tailwind and npm frontend build, content scanning, and Django static output for Coffee House."
---

# Frontend

Read [Django Architecture Guide v3](../../../documents/django-architecture-guide-v3.md), §§1–2, 6 and 7F.

- Keep npm configuration and Tailwind source in `frontend/`, with input CSS at `frontend/src/input.css`.
- Include shared Django templates, app-local templates, and frontend JavaScript sources in Tailwind content discovery. Interpret the guide's example using the installed Tailwind version.
- Build from the frontend directory into `static/css/output.css`, which Django serves through the base template. Edit source styles and regenerate compiled output.
- Verify the project's configured build and confirm classes from both template locations appear in compiled CSS when tooling is available. If the build runs in watch mode, verify the first compilation and then stop the watcher.
