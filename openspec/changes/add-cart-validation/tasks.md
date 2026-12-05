# Tasks

## 1. Cart validation and policy

- [x] 1.1 After add-cart lands, add a shared evaluation for hidden, unavailable, repriced, and quantity-invalid lines. Test issue classification, the current-price subtotal of eligible lines, and the omission of public links for hidden products.
- [x] 1.2 Add explicit price confirmation using the shown current price and existing cart lock. Test increases, decreases, stale submissions, concurrent changes, and quantity edits that preserve the confirmation baseline.
- [x] 1.3 Add the minimum-order setting and restrict editing to authorized administrators. Test zero default, rejected invalid values, exact threshold, below-threshold shortfall, and empty carts.

## 2. Remediation and verification

- [x] 2.1 Extend the responsive cart interface with previous and current price, price difference, confirmation controls, line issues, orderable subtotal, shortfall, and readiness. Verify corrections and removal remain available when readiness is blocked.
- [x] 2.2 Verify the readiness result on PostgreSQL in Docker with migrations and account, catalog, and cart suites. Exercise product changes after a cart is saved and check mobile, tablet, and desktop layouts.

## Workflow follow-up

- The checkout change must evaluate readiness again at submission time and create its own order price snapshots.
