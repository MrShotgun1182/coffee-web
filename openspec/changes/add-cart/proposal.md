# Proposal

## Why

Customers can browse a live catalog and sign in. They need a persistent place to collect products and review quantities and totals before ordering.

## What Changes

- Add one active database-backed cart per customer and at most one line per product.
- Let customers add products, view their cart, replace line quantities, and remove lines.
- Return anonymous visitors to the product after sign-in and require a new explicit add submission.
- Validate availability and quantity rules on the server and show line amounts and a cart total in whole toman.
- Persist a price baseline to support the subsequent cart validation change.

## Capabilities

### New Capabilities

- `shopping-cart`: Customer-owned cart, line mutations, and basic price calculation.

### Modified Capabilities

None.

## Impact

Adds a Django cart app, PostgreSQL migration, responsive cart and product controls, and safe post-login routing. Stale-line handling, minimum order settings, checkout, and payment are outside this change.
