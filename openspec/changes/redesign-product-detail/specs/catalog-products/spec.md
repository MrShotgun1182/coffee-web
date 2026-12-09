## ADDED Requirements

### Requirement: Responsive product ordering
Product detail pages SHALL present Persian RTL gallery, price and order controls in the approved responsive layouts.

#### Scenario: Buyer changes quantity
- **WHEN** a buyer opens an orderable product
- **THEN** quantity starts at its minimum with decrement disabled
- **AND** increment and decrement follow the product step and update the amount, without visible minimum or step instructions

#### Scenario: Buyer uses a phone
- **WHEN** the viewport is narrow
- **THEN** title and price precede the photo, quantity, subtotal and cart action
