# Design

## Context

The dashboard already gates access using the active staff account rule. Catalog product and image models, the Django Admin forms, catalog actions, media storage, and checkout snapshots provide the existing behavior this change builds on. The dashboard shell baseline is currently defined in the completed `add-back-office-dashboard` change.

## Goals / Non-Goals

**Goals:** Share catalog rules across write paths and reuse the responsive Persian back-office shell.

**Non-Goals:** Product deletion, category editing, new catalog tables, and changes to storefront or checkout rules.

## Decisions

- Add server-rendered list, create, and edit routes below `/back-office/products/`. Reuse the dashboard's access check on read and write requests and share navigation that identifies the active section. Apply CSRF protection to the mutation forms.
- Query the staff list independently of storefront visibility. Match name or SKU case-insensitively, combine the query with an exact category filter, and use stable name and SKU ordering. Reuse Persian formatting for prices and status labels.
- Reuse catalog model validation and the product save action. Keep the existing category hierarchy lock around the leaf check. Initialize orderability on the create form only, keeping model defaults and existing records intact.
- Validate the submitted image gallery as a whole before saving. Save the product and gallery database changes in one transaction. Clear the previous primary before assigning another to satisfy the database constraint. Track newly written files for rollback cleanup and remove replaced files only after commit, accounting for references that still use those files.

## Risks / Trade-offs

- Concurrent submissions with the same SKU or a category that stops being a leaf can fail after initial form validation. Surface the known conflicts as form errors and roll back the full submission.
- The dashboard shell delta depends on the earlier dashboard change. Sync or archive the dashboard change before applying this delta to the canonical specs.
