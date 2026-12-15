# Tasks

## 1. Cart persistence and mutations

- [x] 1.1 Add PostgreSQL cart and line models, owner and product uniqueness constraints, decimal quantities, and first-add unit-price baseline. Verify migrations and persistence across independent sessions.
- [x] 1.2 Implement atomic add, change, and removal actions. Test simultaneous first adds, invalid merged quantities, both product availability flags, hidden categories, and owner isolation.
- [x] 1.3 Add and test the shared whole-toman total calculation with half-up rounding per line and multiple-line totals.

## 2. Customer flow

- [x] 2.1 Connect the product CTA to the authenticated cart flow. Test safe local return after login, failed-login retry, default profile redirect, and no cart change until a new explicit submission.
- [x] 2.2 Build responsive cart views and forms for saved lines, totals, empty state, errors, quantity edits, and removal. Verify CSRF enforcement and test at mobile, tablet, and desktop widths.
- [x] 2.3 Run migration checks and the account, catalog, and cart test suites against PostgreSQL in Docker. Verify the product-to-cart flow from both guest and authenticated sessions.
