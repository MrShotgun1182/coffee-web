# Spec Delta

## ADDED Requirements

### Requirement: Atomic promotional checkout

The system SHALL revalidate prices and both limits at submit, atomically reserve winning product quantities and freeze the accepted breakdown for order, payment and invoice.

#### Scenario: Race

- **WHEN** two checkouts compete for the last five boxes
- **THEN** only the first successful commit receives them and the other must confirm revised terms before ordering

#### Scenario: Retry

- **WHEN** a successful attempt repeats
- **THEN** return the original order without duplicate holds or debits

#### Scenario: Failure

- **WHEN** payment prerequisites fail
- **THEN** commit neither the order nor any benefit usage
