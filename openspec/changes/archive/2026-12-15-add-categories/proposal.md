# Proposal

## Why

Products need a consistent category hierarchy before product administration and browsing can be implemented. This change establishes the category portion of CAT-01 in the SRS.

## What Changes

- Introduce categories as the first capability in the Django `catalog` app.
- Support a maximum of two levels: root categories and their immediate children.
- Let administrators create, edit, reorder, activate, and deactivate categories in Django Admin.
- Define effective customer visibility from the category's own active state and its parent's active state.
- Record the contract for the product change: products can be assigned only to categories with no children. Product assignment and public catalog pages are out of scope here.

## Capabilities

### New Capabilities

- `catalog-categories`: Category hierarchy, administrator management, and visibility and assignment rules for downstream catalog features.

### Modified Capabilities

None.

## Impact

Adds the catalog app, its initial PostgreSQL migration, admin integration, and category tests. The product change will depend on the category model and its hierarchy rules.
