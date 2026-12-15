# Design

## Context

See proposal.md and specs/order-shortage-resolution/spec.md. An order currently stores purchased item and price snapshots, a single bank-transfer receipt approval, an immutable invoice, separate payment and fulfillment states, and an optional coordinated delivery window. The planned `complete-order-fulfillment` change adds sourcing, dispatch, delivery, and internal transition history. The SRS calls for phone resolution, preserved invoice values, actual fulfilled quantities, staff cancellation, and manual return records.

## Goals / Non-Goals

**Goals:** Give support one order-level resolution workflow with clear customer consent, agreed final goods, calculated difference, and a simple manual transfer confirmation. Keep repeated writes and concurrent edits consistent.

**Non-Goals:** Tracking warehouse stock, initiating bank transfers, collecting additional payment, automatic invoice rewriting, or customer self-service cancellation.

## Decisions

1. **Keep the original sale immutable.** Store the accepted final quantities and approved substitute snapshots separately from order items and invoice lines. Capture agreed substitute unit and total values when consent is recorded; compare each substitute's total with the value of the corresponding replaced quantity from the original invoice. Retain the customer's telephone decision, staff actor, time, and an audit of subsequent amendments. The final goods valuation is the sum of retained original item quantities at original snapshot prices and approved substitute values. Refuse an outcome worth more than the paid order. A fully cancelled order has zero final goods value.
2. **Handle resolution after any fulfillment stage.** Allow a new shortage report even after delivered while keeping the historical delivery event. Mark an order cancelled when the customer requests complete cancellation and retain the earlier operational state in the audit. An adjustment to final goods does not automatically advance or rewind ordinary fulfillment. Updating an agreement requires a new recorded customer decision and recalculation, rather than overwriting old records.
3. **Track a manual return with minimal input.** Show the computed amount due on staff order detail. Support confirms the amount actually sent outside the site on the same page. Store actor and confirmation time automatically. Allow a partial confirmation only up to the outstanding amount; show remaining due. Do not mark a return complete on calculation alone. If a later agreement increases the amount due, preserve prior confirmations and calculate the new remainder. Reject a later outcome whose due amount would be less than money already confirmed returned, pending separate coordination and a new agreement; this avoids a hidden additional charge.
4. **Protect staff actions.** Reuse the active-staff guard for staff and administrators and owner-scoped order retrieval for customers. Lock the order and compare the expected previous revision in a transaction for resolution and return confirmations. Use server-side calculations from saved invoice snapshots and persisted final goods. Protect forms with CSRF and show stale-state feedback instead of overwriting another staff member's decision.
5. **Expose the result clearly.** On back-office order detail, show unavailable quantities, substitutes, the recorded telephone agreement, amount due, confirmed returns, and remaining amount. On customer order detail, show the original paid total, final goods, cancellation or current status, and confirmed returned amount. Keep support's internal notes and staff identities on the staff page.

## Risks / Trade-offs

- Support can record a transfer that has not actually reached the customer. Restrict confirmations to authorized staff and retain actor and timestamp; financial verification remains an operational step.
- Shortages found after delivery can change the final goods and amount due. Preserve earlier decisions, invoice, and delivery event while displaying the latest agreed outcome.
- A replacement can involve different units or quantities. Compare agreed line totals rather than bare unit prices, and keep the original and substitute descriptions visible to staff.

## Migration Plan

1. Add tables for shortage resolutions, final item snapshots, and manual return confirmations; add a cancellation marker or state without rewriting existing paid invoices.
2. Deploy staff actions and customer reads together. Legacy orders without resolutions retain their original items and status and owe no return.
3. On rollback after live resolutions, preserve database records and take a backup before disabling the staff actions; use a forward fix to avoid losing confirmed manual return records.
