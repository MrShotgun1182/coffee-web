# Proposal

## Why

The storefront intro, category tiles, and product cards take up enough vertical space that café buyers have to scroll to compare products. Use the approved compact layouts to bring categories and products into view earlier.

## What Changes

- Reduce the footprint of the shared Persian header, homepage hero, and category links.
- Show a single row of up to four orderable products on the homepage using live catalog data.
- Fit four cards per row on wide catalog screens and reflow the grid and category navigation on narrower screens.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `storefront-homepage`: Compact homepage and header with a live catalog preview.
- `catalog-products`: Compact responsive listing using shared product cards.

## Impact

Django templates, storefront styles, and the public catalog read for the homepage. No schema migration or new dependency.
