# Tasks

## 1. Delivery configuration

- [ ] 1.1 Add the orders app, migrations, delivery policy, closure dates and slot models. Register configuration in Django admin. Test admin permissions, invalid window durations, deterministic ordering, and the empty configuration. Document how to configure weekdays, closures, coverage text and windows.
- [ ] 1.2 Implement next-day eligibility using a controllable Tehran clock. Test before, at and after 20:00:00, local midnight, closed dates, disabled windows and no configured service.

## 2. Checkout transaction

- [ ] 2.1 Add order and item models with unique order numbers, customer-scoped attempt uniqueness, payment pending and preliminary fulfillment state. Test exact amount and delivery snapshots and constraints.
- [ ] 2.2 Implement customer-bound review tokens and the transactional submit action. Test revalidation of changed price, quantity, visibility, availability, minimum amount, service day, slot time and cutoff. Verify that errors preserve the cart and injected persistence failures leave no partial order.
- [ ] 2.3 Verify retry and concurrency behavior on PostgreSQL. Cover repeat requests, distinct attempts for the same cart, competing cart or catalog updates, and retries after the cutoff or after adding new cart items.

## 3. Customer experience

- [ ] 3.1 Add the cart entry point and Persian checkout form with order summary, address, coverage notice, slots and validation feedback. Test sign-in, cart eligibility, missing address, stale submissions, and checkout without café details.
- [ ] 3.2 Add the private confirmation and redirect to it after submission. Test ownership, the unpaid display and stored details after catalog or delivery edits.

## 4. Integration verification

- [ ] 4.1 Apply migrations on PostgreSQL, run Django checks and the accounts, catalog, cart and orders suites. Exercise the flow from a seeded cart through confirmation and inspect mobile, tablet and desktop layouts.

## Workflow follow-up

- Configure production delivery settings and the real minimum amount before launch.
- Define gateway and bank-transfer verification, invoice issuance and promotion to the sourcing queue in the payment change.
