# Tasks

## 1. Offer data and accounting

- [x] 1.1 Add migrations for offers, immutable item portions and uniquely keyed allocation events with quantity checks and indexes. Test legacy reads.
- [x] 1.2 Implement schedule locking, overlap checks, step validation, customer and shared balances, pause, resume and copy. Test fractional quantities and boundary times.
- [x] 1.3 Add staff permissions, audit history and transactional edit guards for rate, cap and end date.

## 2. Pricing and checkout

- [x] 2.1 Build the shared Decimal quote service. Test five-box totals, changed base prices, partial personal allowances and rounding.
- [x] 2.2 Integrate opt-in reward comparison. Test equal savings, insufficient points, minimum spend, mixed winners and no double debit.
- [ ] 2.3 Extend signed checkout review, lock inputs, reserve and persist portions atomically. Test stale confirmation, simultaneous checkouts, retry and rollback on PostgreSQL.
- [ ] 2.4 Render frozen amounts consistently on order, bank payment, staff detail and invoice views.

## 3. Settlement

- [ ] 3.1 Implement initial and rejection deadlines, review protection, approval, cancellation, synchronous expiry and a scheduled idempotent worker.
- [ ] 3.2 Test cutoff races, late approval, duplicate events, missing receipts, resumed availability and point restoration.
- [ ] 3.3 Integrate cumulative shortages, replacements and refund accounting. Test reductions from ten to seven to four and repeated corrections.

## 4. Customer and staff interfaces

- [ ] 4.1 Add Persian offer cards, details, filter, conditional homepage section and split cart rows. Test hidden, exhausted and personalized states.
- [ ] 4.2 Build single-offer management and history with validation feedback. Verify access denial and preservation of historical purchases.
- [ ] 4.3 Add retained sales, savings, customers, quantities and linked order reports. Reconcile against ledger fixtures after cancellations and shortages.

## 5. Release checks

- [ ] 5.1 Build Tailwind and verify RTL pages at mobile, tablet and desktop widths.
- [ ] 5.2 Run Django checks, migration checks and catalog, cart, orders, loyalty, back-office and promotion tests with PostgreSQL.
- [ ] 5.3 Document expiry scheduling, reconciliation, rollout and rollback in README.MD. Verify ordinary orders with no active offers and run strict OpenSpec validation.
