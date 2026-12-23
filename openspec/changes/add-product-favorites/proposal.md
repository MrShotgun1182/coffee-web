# Proposal

## Why

Customers who find a product they want to revisit currently have to search for it again. A private list lets them save it across sessions without changing their cart.

## What Changes

- Offer a heart control on every product listing card and product detail page.
- Let signed-in customers save and remove products, then revisit them from a Favorites tab in their account.
- Send guests to sign-in and return them to the original page for an explicit choice.

## Capabilities

### New Capabilities

- `product-favorites` — private product bookmarks, storefront controls and authenticated retrieval.

### Modified Capabilities

None. Public browsing, purchase eligibility and the default orders tab retain their current behavior.

## Impact

Adds a Django migration, private catalog actions, account navigation, storefront templates and tests. No changes to pricing, inventory, rewards or checkout. Shared lists and notifications are outside this change.
