# cafe-profile Specification

## Purpose

Customers can maintain optional café contact details and understand when their account information is complete, while staff can use those details to coordinate orders.

## Requirements

### Requirement: Invite a new customer to complete café information
After registration, the system SHALL offer the customer one opportunity to complete café details when they next sign in. The customer SHALL be able to skip the invitation and continue using the site.

#### Scenario: First sign-in after registration
- **WHEN** a newly registered customer signs in for the first time
- **THEN** the customer sees an invitation to add café information with a skip option

#### Scenario: Customer skips the invitation
- **WHEN** the customer skips the invitation and subsequently signs in again
- **THEN** the invitation is not shown again and café fields remain editable in the account page

### Requirement: Store and edit café contact details
The account page SHALL let the signed-in customer save and edit the café name, landline, and mobile independently. Both numbers SHALL be accepted together, and either type SHALL be accepted by itself.

#### Scenario: Café has a landline only
- **WHEN** a customer saves a café name and a valid landline with no café mobile
- **THEN** both values remain available on the account page

#### Scenario: Café provides both numbers
- **WHEN** a customer saves a valid landline and a valid café mobile
- **THEN** both numbers are retained as separate values

#### Scenario: Invalid number
- **WHEN** a customer submits an invalid nonempty landline or mobile
- **THEN** the relevant field shows an error and previously saved profile values remain unchanged

### Requirement: Show account information completeness
The account page SHALL show "complete" only when the customer has a personal name, café name, and at least one café contact number. Otherwise it SHALL show "incomplete". Completeness SHALL reflect the latest saved values and SHALL not require staff verification.

#### Scenario: One contact number suffices
- **WHEN** the customer has saved a personal name, café name, and either café phone number
- **THEN** the account page shows complete information

#### Scenario: Customer removes a required value
- **WHEN** the customer clears the café name or both café phone numbers
- **THEN** the account page shows incomplete information

### Requirement: Keep profile enrichment optional for orders
Registration, checkout, payment, and order history SHALL remain available to customers with incomplete café information.

#### Scenario: Customer skips café information
- **WHEN** a signed-in customer with incomplete information places an otherwise valid order
- **THEN** the order proceeds under the existing checkout rules

### Requirement: Restrict visibility of café information
Active staff and administrators SHALL see the saved café name and both contact numbers while inspecting that customer's order. Other customers SHALL not see those details.

#### Scenario: Staff inspect an order
- **WHEN** authorized staff open an order for a customer with café details
- **THEN** the customer's saved café name, landline, and mobile are visible with the existing customer contact

#### Scenario: Customer attempts to read another profile
- **WHEN** a customer attempts to access someone else's café information
- **THEN** access is denied
