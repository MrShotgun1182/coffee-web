# Proposal

## Why

Customers can explore drinks and take a taste quiz, but cannot discover beans by growing country. A dedicated homepage entry can connect regional flavor profiles to coffees customers can actually order.

## What Changes

- Add a separate illustrated homepage section immediately after the coffee guide banner.
- Open a public Persian map with Ethiopia, Brazil, Colombia and Kenya. Show a farm photo, tasting notes, growing elevation, processing methods and related coffees for each selection.
- Let catalog administrators maintain profiles and assign products, including blends. Reuse existing purchasing rules.

## Capabilities

### New Capabilities

- `coffee-origins`: Accessible geographic discovery, editable profiles and links to eligible products.

### Modified Capabilities

- `storefront-homepage`: Add a dedicated origins entry independent of the product preview and guide.

## Impact

Django catalog models, migrations, admin, public routes, templates, local static assets and tests. Existing products need no initial assignment. Cart, delivery and payment behavior in documents/srs.md remains unchanged.
