# Proposal

## Why

The team buys ordered goods at night for next-morning delivery. When an item cannot be supplied, support needs a simple way to record the customer's decision, the actual goods supplied, and any money returned without losing the original paid order.

## What Changes

- Let active staff and administrators record a shortage whenever it is discovered, including after delivery, and log the telephone agreement with the customer.
- After the call, continue with the accepted available items, use customer-approved equal-priced or cheaper substitutes, or cancel the entire order. Do not collect an additional charge for substitutes in this workflow.
- Retain the original paid invoice and capture the accepted outcome separately. Show the difference between the amount paid and the agreed final goods; support returns the difference, or the full amount on cancellation, outside the site.
- Record the returned amount and confirmation of the manual transfer on the order with minimal staff input. Make the current outcome and refund confirmation visible to the customer, while keeping internal notes private.

## Capabilities

### New Capabilities

- `order-shortage-resolution`: Customer-approved shortage outcomes, substitute and quantity adjustments, complete cancellation, and simple manual refund confirmation.

### Modified Capabilities

None. The repository has no published baseline specs. Earlier in-flight changes already describe receipt review, the customer dashboard, and normal fulfillment.

## Impact

Orders and back-office data, staff order details and actions, customer order details and dashboard, and operational and payment summaries. The normal fulfillment proposal remains compatible with shortage records made before or after delivery. Inventory management, automated payment processing, automated refunds, and self-service cancellation are outside this change.
