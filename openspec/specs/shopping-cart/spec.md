# shopping-cart Specification

## Purpose

Give a signed-in customer a persistent cart for selecting catalog products, managing quantities, and viewing totals before checkout.

## Requirements

### Requirement: Customer-owned active cart

The system SHALL keep one active cart per customer in the database. Cart reads and mutations SHALL be restricted to the authenticated owner. Catalog browsing SHALL remain public.

#### Scenario: An anonymous visitor chooses to add a product

- **WHEN** a signed-out visitor selects the add-to-cart action on a product
- **THEN** the system sends them to sign in and returns them to that product afterward, without adding anything until they submit a new add request

#### Scenario: The customer signs in on another device

- **WHEN** the same customer later signs in on another device
- **THEN** the system shows the items in their saved cart

#### Scenario: Another customer's line is requested

- **WHEN** a customer attempts to access or change a line belonging to another account
- **THEN** the request is denied and the other cart stays unchanged

### Requirement: Add, edit, and remove cart lines

The system SHALL keep at most one line per product per cart. It SHALL validate the current category visibility, product availability, minimum quantity, increment, and unit rules on additions and quantity changes. Line removal SHALL remain available even if the underlying product is no longer orderable.

#### Scenario: Add the same product again

- **WHEN** a customer adds a quantity of a product already in their cart
- **THEN** the system adds that quantity to the existing quantity and stores the result in the existing line if the result is valid

#### Scenario: A proposed quantity is invalid

- **WHEN** an add or replacement would result in a quantity that fails the current product rules, including a zero replacement
- **THEN** the system reports the error and keeps the previous saved quantity unchanged

#### Scenario: A product cannot be ordered

- **WHEN** a customer adds or changes the quantity of a product that is hidden or fails either availability flag
- **THEN** the system rejects the request without changing the saved cart

#### Scenario: Remove a line

- **WHEN** the customer explicitly removes an owned line
- **THEN** the line is removed regardless of its product's current status

### Requirement: Whole-toman cart amounts

The system SHALL display each line amount in toman using the current unit price multiplied by quantity, rounded to the nearest whole toman with ties rounded up. The cart total SHALL be the sum of the rounded line amounts.

#### Scenario: A line amount falls on half a toman

- **WHEN** the unit price multiplied by the quantity yields 12,500.5 toman
- **THEN** the line shows 12,501 toman and contributes that amount to the cart total
