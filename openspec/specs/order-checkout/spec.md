# order-checkout Specification

## Purpose

Turn a customer's ready cart into a private unpaid order with a valid next-day delivery selection and durable price and delivery details.

## Requirements

### Requirement: Administrators configure delivery availability

The system SHALL allow administrators to configure active, ordered two-hour windows, service weekdays, date closures, and a service-area notice. Each window SHALL start and end on the same local date. Window capacity SHALL be unlimited.

#### Scenario: Staff changes availability
- **WHEN** an administrator disables a window or closes a date
- **THEN** affected choices disappear for new checkouts
- **AND** existing orders retain their recorded delivery details

#### Scenario: Invalid window or unauthorized change
- **WHEN** someone submits a window whose duration is not two hours or a customer attempts to edit delivery settings
- **THEN** the system rejects the change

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

### Requirement: Checkout validates the customer and their cart

The system SHALL accept checkout only from an authenticated customer with a ready cart and a nonblank free-text address. Checkout SHALL show the configured coverage notice and SHALL support customers without café details. The server SHALL revalidate the submitted cart before creating an order.

#### Scenario: Customer provides an address
- **WHEN** a signed-in customer with a ready cart opens checkout
- **THEN** checkout shows the cart total, eligible delivery options, an address field, and the coverage notice
- **AND** café details are optional

#### Scenario: Cart no longer matches checkout
- **WHEN** quantities or items change after checkout was shown, prices change, a line becomes hidden or unavailable, a quantity becomes invalid, or the cart falls below the current minimum
- **THEN** the system creates no order and directs the customer to review the cart
- **AND** the saved cart remains available for correction

#### Scenario: Address is missing
- **WHEN** the customer submits an empty or whitespace-only address
- **THEN** the system asks for a valid address and creates no order

### Requirement: Order records preserve checkout details

A successful checkout SHALL atomically save an unpaid order, assign a unique order number, snapshot the address, delivery date and window, item name, SKU, selling unit and size, quantity, unit price, line amounts and total in whole toman, snapshot the configured bank destination, and clear the purchased cart lines. Unpaid orders SHALL remain ineligible for sourcing.

#### Scenario: Catalog or delivery settings change after checkout
- **WHEN** a product price, product detail, or delivery setting is edited after the order is saved
- **THEN** the order confirmation uses the stored details and amounts

#### Scenario: Order write fails
- **WHEN** a failure interrupts persistence of the order or its items
- **THEN** no partial order is saved and the cart lines remain available

### Requirement: Checkout retries are safe

Repeating a successful checkout submission SHALL return the customer's original order. Concurrent submits for the same cart contents SHALL create at most one order.

#### Scenario: Duplicate click or lost response
- **WHEN** a customer repeats the same submission after the first request committed
- **THEN** the response points to the original order, including after the cutoff passes
- **AND** any items added to the cart after that order was placed remain in the cart

#### Scenario: Two tabs submit the same cart
- **WHEN** two simultaneous requests with distinct checkout submissions use the same cart contents
- **THEN** at most one order is created for those contents

### Requirement: Order confirmation is private

The confirmation SHALL show the order number, delivery details, total and current payment state only to the customer who placed the order. The same private page SHALL provide bank transfer instructions and receipt actions when applicable, show the review result, and display the invoice and current delivery schedule after approval.

#### Scenario: Another customer guesses the order URL
- **WHEN** a different signed-in customer requests the confirmation
- **THEN** the system returns a not-found response without disclosing order data

#### Scenario: A customer returns after staff review
- **WHEN** the owner revisits the page after staff decide the receipt
- **THEN** the page shows the current receipt result, including the rejection reason or issued invoice, and the current delivery state

### Requirement: Receipt-based checkout requires a payable total

Receipt-based checkout SHALL require a positive total in toman.

#### Scenario: An otherwise ready cart totals zero
- **WHEN** a customer reaches receipt-based checkout with a zero total
- **THEN** checkout explains that the order requires support and retains the cart
