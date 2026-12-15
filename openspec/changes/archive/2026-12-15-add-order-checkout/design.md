# Design

## Context

The cart has one persistent record per customer. Cart writes lock that record, and the readiness service checks current catalog visibility, availability, quantities, explicit price confirmation, and the configured minimum. Amounts use per-line rounding to whole toman. See [the cart validation change](../add-cart-validation/proposal.md) and [the requirements](../../../documents/srs.md).

## Goals / Non-Goals

**Goals**

- Reuse cart readiness and amount calculation at checkout.
- Preserve the state accepted by the customer in a transaction that also consumes the purchased lines.
- Make the unpaid order usable by a later payment workflow.

**Non-Goals**

- Payment processing, receipt uploads, invoice issuance, fulfillment transitions, and customer order history.
- Holiday feeds, automated address eligibility, slot capacity, and fallback dates beyond the next calendar day.

## Decisions

1. **Represent checkout as a preliminary order.** Use an orders app with `DeliverySlot`, delivery policy and closure records, `Order`, and `OrderItem` following the repository model naming conventions. An order leaves checkout with payment pending and an explicit preliminary fulfillment state. A later payment change can promote verified orders to registered without rebuilding snapshots.
2. **Configure delivery through Django admin.** Keep eligible weekdays, closures, active windows, sort order and coverage text in application data. Default to unavailable until a service schedule and coverage text are configured. Evaluate the next calendar date and the inclusive 20:00:00 boundary with an aware clock and `zoneinfo.ZoneInfo("Asia/Tehran")`. Keep the existing minimum-order setting and whole-toman arithmetic. Set real operating values before launch.
3. **Present a reviewed cart and delivery selection.** Use a customer-bound, signed submission token that records a unique attempt and fingerprints the displayed cart and delivery options. Include cart line identities, quantities, and reviewed prices in the fingerprint. Compare the selected date and slot against the selection shown and current server values. Use current server data for totals, validation, and all snapshots. Render the checkout entry, validation errors and confirmation using existing Django template patterns and Persian RTL styling.
4. **Serialize order creation with cart writes.** In an atomic action, lock the customer's cart using the existing lock. Look up an existing order for the customer and attempt before evaluating current eligibility. Stabilize the relevant catalog and delivery rows for the final read and write, using a consistent lock order and deliberate handling of settings that can be absent or newly created. Re-evaluate the cutoff after lock acquisition, use the readiness service on fresh data, and verify the submitted selection. Save the order and items and delete the purchased lines in the same transaction. Enforce uniqueness for the order number and the customer-attempt pair in the database. A second attempt with a different token sees the consumed cart. Keep confirmation queries scoped by customer, regardless of the order identifier format.

## Risks / Trade-offs

- A price, quantity rule, setting, or window can change while checkout is open. Revalidate under the transaction and return the user to the relevant review step when the submission is stale.
- Transactions that lock catalog, cart and settings rows can contend. Limit lock scope, acquire shared locks in a consistent order, and test competing cart, admin and checkout requests against PostgreSQL.
- Consuming the cart at order creation requires the later payment step to resume using the stored order. Payment retries can refer to that order and its stored amounts.

## Migration Plan

Add orders and delivery tables with Django migrations. Existing accounts, carts, and catalog data require no backfill. Administrators configure delivery before enabling customer checkout in an operational environment. Rollback uses the previous application version while retaining saved order tables and data.

## Open Questions

The production slot times, service days, date closures, coverage text and minimum amount are values to supply before launch. The rule for receipts submitted before the cutoff and approved later belongs to the bank-transfer change.
