# customer-dashboard Specification

## Purpose

Give customers access to their own orders, payment history and account navigation.

## Requirements

### Requirement: Customer order dashboard
The authenticated profile page SHALL initially show the customer's own orders newest first with number, current status, toman total and details link.

#### Scenario: Returning customer
- **WHEN** a signed-in customer visits the dashboard
- **THEN** only their orders are listed and each links to its existing detail page

#### Scenario: First visit before purchase
- **WHEN** the customer has no orders
- **THEN** a Persian empty state and catalog link are visible

#### Scenario: Account information
- **WHEN** the customer opens account information
- **THEN** they can edit their name, view their mobile number and sign out
