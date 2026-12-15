# Proposal

## Why

Paid orders currently stop at ready for sourcing. Staff need to record fulfillment through delivery and customers need to see the current order status.

## What Changes

- Let active staff and administrators advance paid orders one step at a time from ready for sourcing to sourcing, out for delivery, and delivered.
- Permit correction to the immediately preceding fulfillment status with a required reason. Retain every transition, its actor, and its timestamp for internal audit.
- Show customers the current status of their own orders without a timeline or per-stage times.
- Expose operational status filters and transition controls in the existing Persian back office.

## Capabilities

### New Capabilities

- `order-fulfillment`: Staff-controlled fulfillment transitions, corrections, audit records, and customer-facing current status.

### Modified Capabilities

None. The repository has no published baseline specs. Existing change specifications describe the earlier checkout and customer dashboard behavior.

## Impact

Orders models, migration, transactional actions, back-office order list and detail, customer order views, and focused regression checks. Payment approval and delivery coordination remain the entry points to ready for sourcing. Shortages, cancellation, refunds, gateway payment, courier assignment, and customer notifications are separate work.
