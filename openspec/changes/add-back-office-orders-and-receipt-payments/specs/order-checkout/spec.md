# Order Checkout Delta

## MODIFIED Requirements

### Requirement: Checkout offers eligible next-day delivery

The system SHALL calculate the next calendar date and cutoff using Asia/Tehran. That date SHALL be offered only if it is a service day with an active window and the current Tehran time is strictly before 20:00:00. The same rules SHALL apply when the customer submits a new checkout.

#### Scenario: Cutoff boundary
- **WHEN** tomorrow is a service day with an active window and a new checkout is submitted at exactly 20:00:00 Tehran time
- **THEN** the submission fails the cutoff check and the cart remains available

#### Scenario: Before the cutoff
- **WHEN** tomorrow is a service day with an active window and a new checkout is submitted before 20:00:00 Tehran time
- **THEN** the submission passes the cutoff check

#### Scenario: After the cutoff
- **WHEN** checkout is submitted after 20:00:00 on the same local date
- **THEN** the system rejects the new order

#### Scenario: No eligible next-day window
- **WHEN** tomorrow is closed, no active window exists, or today's cutoff has been reached
- **THEN** checkout explains that next-day delivery is unavailable
- **AND** the customer can return to their cart

#### Scenario: Delivery selection goes stale
- **WHEN** the submitted window is disabled, its shown times have changed, or the submitted date is no longer eligible
- **THEN** no order is created and the customer is shown current availability

### Requirement: Order records preserve checkout details

A successful checkout SHALL atomically save an unpaid order, assign a unique order number, snapshot the address, delivery date and window, item name, SKU, selling unit and size, quantity, unit price, line amounts and total in whole toman, snapshot the configured bank destination, and clear the purchased cart lines. Unpaid orders SHALL remain ineligible for sourcing.

#### Scenario: Catalog or delivery settings change after checkout
- **WHEN** a product price, product detail, or delivery setting is edited after the order is saved
- **THEN** the order confirmation uses the stored details and amounts

#### Scenario: Order write fails
- **WHEN** a failure interrupts persistence of the order or its items
- **THEN** no partial order is saved and the cart lines remain available

### Requirement: Order confirmation is private

The confirmation SHALL show the order number, delivery details, total and current payment state only to the customer who placed the order. The same private page SHALL provide bank transfer instructions and receipt actions when applicable, show the review result, and display the invoice and current delivery schedule after approval.

#### Scenario: Another customer guesses the order URL
- **WHEN** a different signed-in customer requests the confirmation
- **THEN** the system returns a not-found response without disclosing order data

#### Scenario: A customer returns after staff review
- **WHEN** the owner revisits the page after staff decide the receipt
- **THEN** the page shows the current receipt result, including the rejection reason or issued invoice, and the current delivery state

## ADDED Requirements

### Requirement: Receipt-based checkout requires a payable total

Receipt-based checkout SHALL require a positive total in toman.

#### Scenario: An otherwise ready cart totals zero
- **WHEN** a customer reaches receipt-based checkout with a zero total
- **THEN** checkout explains that the order requires support and retains the cart
