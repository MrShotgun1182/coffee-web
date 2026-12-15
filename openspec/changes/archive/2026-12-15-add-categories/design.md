# Design

## Context

The SRS defines a category UUID, name, optional parent, sort order, active flag, and timestamps. The existing Django scaffold runs on PostgreSQL in Docker and already has a trusted admin flow through accounts.

## Goals / Non-Goals

**Goals**

- Establish a reliable category hierarchy and administrative workflow before introducing products.
- Provide reusable read rules for effective customer visibility and leaf eligibility.

**Non-Goals**

- Product models, product assignment UI, public catalog pages, and bulk taxonomy operations.

## Decisions

1. **Keep categories in the catalog app.** Create `CategoryModel` with the SRS fields and an optional self-reference. Order sibling lists by ascending sort order with a stable tie-breaker. Set a default sort order of zero and an active default for new categories, with both values editable in admin.
2. **Validate changes from both directions.** Validate the selected parent and whether the category already has children. Protect self-parenting at the database boundary as well. Serialize hierarchy writes within a PostgreSQL transaction and re-check the relevant relationships after acquiring the lock so concurrent reparenting cannot bypass validation. Expose useful validation messages in Django Admin.
3. **Manage state without cascading writes.** Keep child active flags independent and compute effective visibility from the parent and child flags. Keep the read logic in catalog repositories so downstream views can reuse it without direct ORM access.
4. **Expose leaf eligibility independently of visibility.** Determine leaf status from all children, including inactive ones. The future product change should use the rule on assignment and preserve it when an administrator adds or moves a child beneath a category that already owns products.
5. **Start with the existing admin boundary.** Use Django Admin for create, edit, ordering, and activation. Keep hard deletion out of the admin workflow in this change.

## Risks / Trade-offs

- A move can invalidate records other than the row being edited. Re-read parent and child relationships inside the serialized mutation and test concurrent edits.
- A hidden descendant can be accidentally exposed by a caller that filters only its own flag. Use the same effective visibility query for downstream public reads.

## Migration Plan

Add an initial catalog migration and verify it against the existing accounts schema on PostgreSQL in Docker. Existing account data does not require transformation.
