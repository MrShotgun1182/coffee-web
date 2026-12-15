# cart-readiness Specification

## Purpose

Help customers resolve catalog changes and identify whether their saved cart meets the merchandise minimum before checkout.

## Requirements

### Requirement: Explicit price confirmation

The system SHALL compare current unit prices with each line's last confirmed unit price. It SHALL show the old price, current price, and difference and SHALL block readiness until the customer explicitly confirms a changed price. Both increases and decreases SHALL require confirmation. Confirmation SHALL apply only to the exact price shown to the customer.

#### Scenario: A price increases or decreases

- **WHEN** a product's current price differs from the saved confirmation baseline
- **THEN** the cart shows both prices and their difference in toman and reports that confirmation is required

#### Scenario: A shown price changes before confirmation

- **WHEN** a customer submits confirmation after the shown price has changed again
- **THEN** the system leaves the confirmation baseline unchanged and presents the latest price for review

#### Scenario: Quantity is edited on a repriced line

- **WHEN** a customer changes the quantity of a line with an unconfirmed price
- **THEN** a valid quantity change saves without implicitly confirming the new price

### Requirement: Unavailable and invalid saved lines

The system SHALL retain saved lines that become unavailable or fail current quantity rules. It SHALL show why each affected line cannot be ordered, exclude such lines from the orderable subtotal, and block readiness until those lines are corrected or removed.

#### Scenario: A product or its category is no longer available

- **WHEN** either product availability flag is false or the product's category is no longer publicly visible
- **THEN** the cart retains the line, marks it unavailable, and lets the customer remove it
- **AND** when the category is hidden, the cart does not show a public link to the product

#### Scenario: A saved quantity no longer matches the product rules

- **WHEN** a product remains orderable but its saved quantity fails the current rules
- **THEN** the cart explains the mismatch and lets the customer submit a valid replacement or remove the line

### Requirement: Configurable minimum order amount

The system SHALL let authorized administrators set a nonnegative minimum order amount in whole toman, defaulting to zero. The minimum applies to readiness and SHALL NOT prevent customers from saving or editing the cart.

#### Scenario: A cart is below the minimum

- **WHEN** the orderable subtotal is less than the configured minimum
- **THEN** the cart shows the shortfall in toman, allows editing, and reports that it is not ready

### Requirement: Readiness and orderable subtotal

A cart SHALL be ready only when it has at least one orderable line, all saved lines are valid, all current prices are confirmed, and its orderable subtotal meets the minimum. The orderable subtotal SHALL sum valid lines at current prices using the cart rounding rule.

#### Scenario: A price is awaiting confirmation

- **WHEN** a valid line has an unconfirmed current price
- **THEN** the line contributes its current amount to the subtotal and the cart is not ready

#### Scenario: A nonempty cart exactly meets the minimum

- **WHEN** all lines are valid and confirmed and their subtotal equals the configured minimum
- **THEN** the cart reports readiness without creating an order

#### Scenario: The cart is empty with a zero minimum

- **WHEN** a customer has no items and the minimum is zero
- **THEN** the cart is not ready
