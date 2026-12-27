# Limited product discounts

## Why

Coffee House buys goods after taking orders. A café should still be able to order five boxes when only three qualify for a promotion. Staff need a predictable promotion budget and a record of what customers actually saved.

## What Changes

- Schedule one percentage offer per product with shared and optional customer limits.
- Quote mixed prices, compare rewards and reserve only winning quantities at checkout.
- Track payment, expiry, cancellations and short deliveries across reports and invoices.

## Capabilities

### New Capabilities

- `product-discounts` — offer rules, availability and quantity accounting.

### Modified Capabilities

- `back-office-product-management` — manage, copy and report on individual offers.
- `storefront-homepage` — feature current offers.
- `catalog-products` — filter and display offers.
- `shopping-cart` — preview split prices.
- `purchase-rewards` — select one benefit per portion.
- `order-checkout` — reserve atomically and freeze prices.
- `bank-transfer-receipts` — enforce payment windows for reserved offers.
- `order-shortage-resolution` — preserve discounted quantities first.

## Impact

Add PostgreSQL tables, Django pricing and settlement services, scheduled expiry, staff permissions and Persian templates. Preserve historical orders and normal ordering after exhaustion. Exclude bulk campaigns, inventory limits and fixed-price offers.
