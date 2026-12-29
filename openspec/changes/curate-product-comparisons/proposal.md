## Why

Today a visitor leaves product details, searches a second time and chooses from a potentially unrelated catalog. Support already knows which alternative best explains a product. A named, one-click comparison should communicate that recommendation and remain useful when the original product cannot be ordered.

## What Changes

- Let active support staff set, replace or explicitly clear one optional comparison target on the Persian product editor. Show its effective status in product management.
- Replace the detail page's generic picker link with a link naming the eligible target. Keep the two existing product cards, live prices and independent actions. Keep comparison off cards.
- **BREAKING** Retire manual selection through the catalog and restrict the existing ordered pair URL to the current recommendation. Stale public pairs return to the original product with an explanation. Hidden or missing items stay undisclosed.
- Start empty. No guessed matches, reciprocal writes, personalization, bulk assignment or changes to pricing, orders or checkout.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `back-office-product-management` adds staff recommendation editing, status and lifecycle safeguards.
- `catalog-products` changes the Compare products requirement from free pair selection to curated comparison.

## Impact

A future implementation needs an additive catalog migration, staff form and lookup, storefront reads and templates, legacy showcase cleanup protection, tests and a staged rollout. This proposal changes documentation only. The first public release needs curated pairs prepared by staff or the comparison action will initially disappear for every product.
