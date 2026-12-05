# Proposal

## Why

With category administration in place, customers need a public product catalog and administrators need a way to manage product details, pricing, availability, and images.

## What Changes

- Add products and optional image galleries within the catalog app. A nonempty gallery requires exactly one primary image.
- Store and display price in toman per selling unit. Use the same selling unit for the minimum quantity and ordering step.
- Expose public product listing and details. Products in visible categories remain listed when unavailable. Both active and orderable flags must be true to permit ordering.
- Preserve leaf-only product assignment when categories change.
- Record login before adding to cart as a requirement for the later cart change.

## Capabilities

### New Capabilities

- `catalog-products`: Product administration, pricing, quantity rules, image galleries, and public browsing.

### Modified Capabilities

None.

## Impact

Adds PostgreSQL tables, Django Admin forms, public catalog views and templates, Pillow for image validation, and persistent Docker media storage. Cart and checkout operations are outside this change.
