# Proposal

## Why

Coffee Web customers can resolve cart issues and confirm current prices. Checkout gives them a way to select next-day delivery and save an order for the later payment step.

## What Changes

- Let signed-in customers proceed from a ready cart to a Persian checkout form with a free-text address, a coverage notice, and eligible two-hour delivery windows.
- Let administrators configure delivery windows, service weekdays, date closures, and coverage text.
- Apply the next-day cutoff at 20:00 Tehran time and validate the cart and delivery selection again on submission.
- Save an unpaid order with immutable item and delivery snapshots. Retrying a successful submission returns the same order.
- Show a private order confirmation with its number, delivery details, and total.

## Capabilities

### New Capabilities

- `order-checkout`: Delivery configuration, server-side checkout validation, atomic order creation, and private confirmation.

### Modified Capabilities

None.

## Impact

Depends on the implemented [cart-readiness change](../add-cart-validation/proposal.md). Adds an orders Django app, staff configuration in Django admin, and customer checkout and confirmation pages. Payment, receipt review, invoicing, order history, and fulfillment are follow-up changes. Unpaid orders are ineligible for sourcing.
