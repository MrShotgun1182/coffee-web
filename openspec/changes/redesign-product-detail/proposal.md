## Why

Buyers need to inspect a product, understand the selling unit and see the cost of the selected quantity without losing their place. The approved [four-width preview](preview.png) puts product photography first on phones and keeps purchasing beside it on larger screens.

## What Changes

- Adopt the approved RTL layout at 320, 390, 768 and 1440 pixels. Surface up to three highlights, availability, offer terms, quantity, total and the existing curated comparison.
- Add swipe and zoom, animated favorite and order feedback, a mobile purchase bar and independent specification and description disclosures.
- Resolve the previous conflicting mobile and desktop placement rules. Preserve existing purchase, visibility and curation policies.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `catalog-products` updates detail presentation and responsive ordering.

## Impact

The eventual work concerns the Django detail view, template, scoped assets and tests. The approved image is a design reference with sample products and prices. This proposal has no runtime effect. No migration, new product fields, shared card redesign or change to staff recommendations is planned.
