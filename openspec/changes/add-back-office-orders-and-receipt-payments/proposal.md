# Proposal

## Why

Coffee Web saves unpaid next-day orders. Customers need a way to submit proof of payment, and staff need a workspace to find orders, review receipts, and release paid orders for sourcing when delivery is feasible.

## What Changes

- Activate Orders and Payments and Receipts in the Persian back office. Staff can search and filter all orders, inspect order details, and review submitted receipts.
- Display the full order amount, an order-specific snapshot of the configured bank destination, and the receipt deadline to the customer. Accept one bank transfer for the full amount and one image under review at a time.
- Review receipts manually. Record the staff decision, show rejection reasons, and issue one private invoice when payment is approved.
- **BREAKING** Close both new checkout and receipt submission at exactly 20:00 Tehran time on the day before the original delivery date. Staff can review timely receipts after that deadline.
- Release paid orders for sourcing if approval occurs before the original window starts. At or after its start, hold the paid order until staff record their coordination with the customer and choose a future delivery window.

## Capabilities

### New Capabilities

- `bank-transfer-receipts` governs bank destination configuration, receipt submission and review, and private invoices.
- `back-office-orders` governs staff order search, details, receipt queues, sourcing eligibility, and delivery coordination.

### Modified Capabilities

- `order-checkout` uses an exclusive 20:00 cutoff, snapshots the bank destination, and exposes the receipt workflow and subsequent status on the private confirmation.
- `back-office-dashboard` enables the Orders and Payments and Receipts navigation entries and displays the new payment states in Persian.

## Impact

Extends the existing orders and back-office apps, customer confirmation, Django Admin settings, and delivery rules. Adds database records for receipts, invoices, and delivery coordination, plus private image storage. Gateway payments, SMS, sourcing and dispatch operations, cancellations, and refunds remain follow-up work.
