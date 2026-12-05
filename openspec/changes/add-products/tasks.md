# Tasks

## 1. Product and image persistence

- [x] 1.1 Add product and image models and migrations. Verify unique SKU, positive quantity settings, toman pricing, and the primary image constraint on PostgreSQL.
- [x] 1.2 Enforce leaf assignment and guard category edits under the shared hierarchy lock. Test both directions and test the quantity rule.

## 2. Admin and public catalog

- [x] 2.1 Add admin product and inline gallery management. Test zero images, invalid primary selections, and primary replacement.
- [x] 2.2 Add public list and detail pages with category visibility, toman price, and availability. Test anonymous access, all flag combinations, and hidden categories.
- [x] 2.3 Persist product media in Docker and verify uploaded images and compiled Tailwind CSS are served in development.

## 3. Verification

- [x] 3.1 Apply migrations and run checks and account/catalog tests against PostgreSQL in Docker.

## Workflow follow-up

- In the cart change, require authentication before adding an item to the cart. Keep product browsing public.
