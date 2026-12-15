# Design

## Context

See proposal.md. Orders currently have separate payment and fulfillment status fields. Approved receipts and coordinated delivery windows release paid orders into `ready_for_sourcing`. The existing back-office guard allows active `is_staff` users, including active administrators. The customer dashboard and confirmation already render the order's status label. Existing published baseline specs are empty; relevant earlier behavior lives in the checkout, back-office orders, and customer dashboard changes.

## Goals / Non-Goals

**Goals:** Keep fulfillment actions consistent under retries and simultaneous requests while retaining an internal audit trail. Preserve the existing payment and delivery coordination flows.

**Non-Goals:** Changing prices, invoice snapshots, payment review, delivery schedule, or recording actual courier or customer receipt evidence.

## Decisions

1. Extend `OrderModel.Status` with sourcing, out for delivery, and delivered. Continue using the order's existing `payment_status` and current scheduled delivery window. Use the existing active-staff guard for both staff and administrators. Add a dedicated transition history record with order, previous status, new status, actor, timestamp, and optional reason. Keep the existing immutable invoice and order snapshots intact.
2. Provide a server-side transition action that locks the order, validates paid state, expected previous status, adjacent transition and mandatory correction reason, and saves status and history in one transaction. Revalidate inside the transaction rather than trusting submitted action labels. Stale or repeated submissions produce a conflict or explanatory feedback without a second transition. Corrections can move delivered to out for delivery, out for delivery to sourcing, and sourcing to ready for sourcing; repeat advancement remains possible after correction and creates a new history entry.
3. Use a protected form on the existing back-office order detail for advance and correction. Show full internal transition history there, with the correction reason. Extend the order-list status filter to include the new operational states without removing its current filters. Reuse existing customer-facing status labels in the order dashboard and confirmation; do not expose history or timestamps to customers.

## Risks / Trade-offs

- An erroneous delivered status might be observed by a customer before correction. Show the corrected current state on subsequent views and retain a full internal audit.
- Concurrent requests may reach the same order. Serialize transition writes with a row lock and compare the submitted expected status inside the transaction; verify this behavior on PostgreSQL.
- Older orders have no transition history. Their current saved status remains authoritative, and the detail page treats missing history as an empty audit list.

## Migration Plan

1. Add the transition-history table and status choices without rewriting existing order records.
2. Deploy the action and staff form along with customer status labels and status filters. Existing orders can advance from `ready_for_sourcing` when paid.
3. On rollback after live transitions, retain a database backup and transition records; use a forward fix before reverting application code that cannot display the new states.
