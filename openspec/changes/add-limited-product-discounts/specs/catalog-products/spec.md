# Spec Delta

## ADDED Requirements

### Requirement: Promotional product discovery

The system SHALL link to discounted products from the homepage without a discount switch on the product list and show the original and special prices, percentage, remaining quantity with unit and applicable personal limit and end date on cards and detail pages.

#### Scenario: Base price

- **WHEN** a 20% product moves from 500000 to 600000 toman
- **THEN** show 480000 instead of 400000 for new purchases and preserve earlier orders

#### Scenario: No allowance

- **WHEN** a customer exhausts their allowance
- **THEN** show regular terms to them and retain the offer for other eligible customers
