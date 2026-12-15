# Tasks

## 1. Payment data and checkout

- [x] 1.1 Add the bank destination and support contact settings, receipt and invoice records, payment and delivery states, and delivery coordination records. Test constraints and migration of legacy unpaid orders on PostgreSQL.
- [x] 1.2 Add the payment prerequisites and destination snapshot to checkout. Test configuration changes, missing destination, zero amount, preserved cart contents, legacy orders, and checkout replay. Document setup in the README.
- [x] 1.3 Apply the exclusive 20:00 Tehran cutoff to checkout and calculate each order's receipt deadline from its original delivery date. Test before, at and after the boundary, plus retries and the transition to the next local date.

## 2. Customer receipt and invoice pages

- [x] 2.1 Upload and retrieve receipts through protected routes and private storage. Test supported decoded formats, invalid and oversized files, cross-account access and failed-upload cleanup. Document private storage setup.
- [x] 2.2 Show the saved payment instructions, upload form, under-review status, rejection feedback, support contact, expiration state and current delivery schedule. Test late rejection, replacement before the deadline, simultaneous uploads, and a pending receipt that survives the cutoff.
- [x] 2.3 Render the private invoice from immutable order details. Verify owner access, stable quantities and prices after catalog edits, and preserved invoice totals after delivery coordination.

## 3. Staff order and payment workflows

- [x] 3.1 Add the RTL order list and details, receipt review queue and sourcing and coordination filters. Verify all-order visibility, combined search and filters, receipt history, staff restrictions, and consistent navigation.
- [x] 3.2 Implement staff approval and rejection with audit fields, a required rejection reason, and atomic payment, invoice and sourcing transitions. On PostgreSQL, verify simultaneous decisions, repeat submissions, approval without a tracking number, and rollback on invoice failure.
- [x] 3.3 Add the future-window coordination action and record the actor, note, timestamp and revised window. Test approval before, at and after the original start, rejection of stale or closed slots, preserved original schedule, and release after a valid update.
- [x] 3.4 Update Persian payment labels on the dashboard and verify it still displays five recent orders with stable sorting and unchanged registration totals.

## 4. Integration verification

- [x] 4.1 Exercise checkout through receipt approval, invoice visibility and sourcing release, and the branch where late approval requires delivery coordination. Verify the customer and staff flows at mobile, tablet and desktop widths.
- [x] 4.2 Run Django system checks, migration drift checks and the application suite on PostgreSQL, including cart, checkout and existing back-office regression tests.

## Workflow follow-up

- Before archiving this change, publish the existing spec deltas from `add-order-checkout`, `add-back-office-dashboard`, and `add-back-office-product-management` into the main specs. Apply the dashboard delta before its product-management update.
