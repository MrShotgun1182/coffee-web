# Proposal

## Why

The back-office sidebar already includes Products, but staff cannot manage catalog entries from their daily workspace. Enable staff to maintain products and their availability in the Persian back office, addressing CAT-02 in the project requirements.

## What Changes

- Activate Products in the back-office sidebar with a searchable, category-filtered product list and links to create and edit products.
- Allow active staff to manage existing catalog fields and optional image galleries through Persian forms.
- Default the create form to a product that requires staff to explicitly enable ordering. Preserve existing catalog visibility and orderability rules.
- Product deletion and category administration are outside this change.

## Capabilities

### New Capabilities

- `back-office-product-management` — Staff access, product listing, creation, and editing.

### Modified Capabilities

- `back-office-dashboard` — Enable the Products navigation entry while retaining the other forthcoming sections.

## Impact

Updates back-office routes, views, templates, and tests. Reuses existing catalog storage, validation, and storefront behavior.
