# Spec Delta

## ADDED Requirements

### Requirement: Payment windows for promotional orders

The system SHALL hold product allocations for 30 minutes from submission or rejection capped at the existing 20:00 Tehran cutoff on the day before original delivery, preserving ordinary orders.

#### Scenario: Review

- **WHEN** a valid receipt arrives before expiry
- **THEN** retain the reservation throughout review even past cutoff and convert it to consumption exactly once on approval

#### Scenario: Rejected

- **WHEN** a receipt is rejected at 19:50 on cutoff day
- **THEN** allow resubmission only before 20:00 and release immediately if rejection occurs at or after cutoff

#### Scenario: Timeout

- **WHEN** the deadline arrives without a receipt under review or approved payment
- **THEN** expire the unpaid attempt, release holds and restore applicable rewards once, reject late uploads and require fresh checkout

#### Scenario: Cancellation

- **WHEN** an order is cancelled before or after approval
- **THEN** reverse held or consumed quantities once without disturbing other allocations
