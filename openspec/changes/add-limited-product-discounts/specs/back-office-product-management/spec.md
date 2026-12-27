# Spec Delta

## ADDED Requirements

### Requirement: Discount management and reporting

The system SHALL provide authorized staff a dedicated management area with create, inspect, edit, pause, resume, copy and history for individual offers.

#### Scenario: Edit

- **WHEN** 40 units sold and 10 held
- **THEN** allow a cap of 50 or more and valid end changes, reject lower caps and require stopping and creating a new offer for a rate change

#### Scenario: Copy

- **WHEN** staff copy an offer
- **THEN** require fresh quota and schedule confirmation with independent history and unchanged prior orders

#### Scenario: Report

- **WHEN** staff inspect an offer
- **THEN** show status including exhaustion, sold, reserved and remaining quantities, total savings, net promoted sales, distinct purchasing customers and linked orders adjusted for reversals

#### Scenario: Access

- **WHEN** unauthorized users submit an edit or request sales data
- **THEN** deny access without changes or disclosure
