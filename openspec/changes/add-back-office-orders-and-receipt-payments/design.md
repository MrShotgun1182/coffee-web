# Design

## Context

The Django order already stores immutable item, amount, and original delivery snapshots. Its current payment and order states are pending and awaiting payment. Checkout uses Asia/Tehran and currently accepts exactly 20:00. The existing active-staff guard and RTL shell are shared by the dashboard and product pages. See [proposal.md](proposal.md).

## Goals / Non-Goals

**Goals:** Preserve the existing checkout and order as the record of sale. Keep the receipt decision, payment, invoice, and delivery eligibility consistent under retry, concurrency, and failure.

**Non-Goals:** This change ends at sourcing eligibility. Gateway payment, SMS, refunds, and downstream fulfillment workflows remain separate changes.

## Decisions

1. **Keep financial and operational states separate.** Keep the order's payment status synchronized with receipt review (`pending`, `under_review`, `rejected`, `paid`). Keep fulfillment state at `awaiting_payment`, `ready_for_sourcing`, or `needs_delivery_coordination`. Compute submission expiry for display from the original deadline and latest receipt instead of depending on a scheduled job. The dashboard's existing order-count and registered-value metrics continue to use saved orders and their registration dates.

2. **Store durable snapshots and decisions.** Add a singleton bank destination managed in Django Admin and capture the shown destination on the order. Store each receipt as a separate attempt with a private storage key, submission time, decision, actor, decision time, and reason on rejection. For this single payment method, the approved receipt and order paid state record the verified transfer. Use a one-to-one invoice with a unique number, issue time, and total. Render line details from the existing immutable order items. Store the revised delivery schedule in a separate record with its note, actor, timestamp, and window snapshot. The customer and staff views can resolve the current schedule without overwriting checkout details.

3. **Enforce the transitions in transactional order actions.** Lock the order for upload registration, approval, rejection, and rescheduling. Add database constraints for at most one under-review receipt, at most one approved receipt, and at most one invoice per order. Evaluate eligible receipt submission using server time and record the first committed decision. Approval uses one timestamp for the review, invoice, and comparison with the original start. A retry or stale decision reads the recorded result. Revalidate the selected future window and service date when saving coordination, then save the reschedule and sourcing release together.

4. **Use one cutoff at the matching local date.** Reject new checkout and receipt submissions at 20:00 inclusive. Calculate each receipt deadline using the day before the original delivery date in Asia/Tehran. An already committed checkout replay still returns its original order, and a timely receipt remains reviewable until decided. The product decision in this change replaces the inclusive cutoff and suggested same-evening review constraint in the SRS for this workflow. Preserve the existing next-day window rules for checkout. Staff rescheduling can select a later eligible service date and does not reopen checkout or receipt submission.

5. **Authorize receipt access independently of product media.** Use the existing owner lookup and active-staff guard. Serve validated images from private storage via an authorized response with private cache controls. Apply the 5 MB limit to the file bytes and decode with the supported image formats on the server. Remove files created by failed submissions and keep rejected attempts available for audit. Use protected POST actions for decisions and scheduling. Use the existing Django Admin to configure the destination and a support contact for expired rejections.

6. **Keep the review workflow in the back office.** Use separate Orders and Payments and Receipts navigation entries under the existing RTL shell. Provide a review queue for pending receipts, with access to order details and prior decisions. Expose ready and coordination queues as order views or filters. Preserve existing pagination and filtering conventions where available. Render manual payment instructions, expiry, decision feedback, invoice and current schedule on the existing customer order page.

## Risks / Trade-offs

- Receipt images may be misleading or reused. A staff member decides based on the submitted image and any manual checks needed to verify it. This change requires neither a tracking number nor automated matching across orders.
- A receipt can be approved after the original window has started. The approval and invoice are recorded immediately. The order stays in the coordination queue until staff record a valid future window and customer coordination.
- Payment cannot proceed until a destination is configured. Present an unavailable message before a new checkout can consume the cart. This workflow requires a positive amount and directs zero-total cases to support without consuming the cart.
- This change uses a separate storage location for financial media. Back up files with the corresponding database records and preserve both during rollback.

## Migration Plan

1. Apply additive migrations for destination snapshots, receipt attempts, invoices, and coordination records. Preserve existing unpaid orders and their snapshots.
2. Configure the bank destination and support contact before enabling receipt-based checkout. For an existing unpaid order with an open receipt window and no destination snapshot, persist the configured destination on first display before accepting an upload. Existing expired orders remain visible without payment instructions for a new transfer.
3. Deploy private storage and the customer and staff routes together. Check access and the cutoff against a PostgreSQL-backed environment.
4. If rollback is needed after approvals have occurred, take a database and private-storage backup and pause writes before reverting application pages. Retain payment records and files for reconciliation. Use a forward fix to resume receipt processing.
