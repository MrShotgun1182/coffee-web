# order-fulfillment Specification

## Purpose

Tracks paid orders through sourcing and delivery with auditable staff actions and a clear current status for the customer.

## Requirements

### Requirement: Advance paid orders through fulfillment
The system SHALL allow active staff and administrators to advance a paid order from ready for sourcing to sourcing, then out for delivery, then delivered, one adjacent step at a time.

#### Scenario: Advance an eligible order
- **WHEN** an authorized operator advances a paid order in ready for sourcing
- **THEN** its status becomes sourcing and the change is recorded

#### Scenario: Advance through dispatch and delivery
- **WHEN** an authorized operator advances an order in sourcing or out for delivery
- **THEN** its status becomes out for delivery or delivered respectively

#### Scenario: Reject invalid advances
- **WHEN** an operator tries to advance an unpaid order, an order awaiting delivery coordination, an order already delivered, or an order to a nonadjacent state
- **THEN** the system rejects the request without changing status or recording a successful transition

### Requirement: Correct an erroneous fulfillment status
Active staff and administrators SHALL be able to move an order from sourcing, out for delivery, or delivered to its immediately preceding fulfillment status by providing a nonblank reason. The system SHALL retain previous history.

#### Scenario: Correct a mistaken status
- **WHEN** an authorized operator supplies a reason to correct out for delivery
- **THEN** the status becomes sourcing and the correction, reason, actor, and time are retained alongside earlier transitions

#### Scenario: Reject an unsupported correction
- **WHEN** an operator omits the reason, tries to skip backward, or tries to correct ready for sourcing
- **THEN** the status and transition history remain unchanged

### Requirement: Restrict and audit fulfillment changes
The system SHALL accept fulfillment changes only from authenticated active staff or administrators through protected submissions and SHALL record the old status, new status, actor, and time for each successful change.

#### Scenario: Customer attempts a change
- **WHEN** a customer sends a fulfillment change request
- **THEN** access is denied and the order and history stay unchanged

#### Scenario: Two operators act on the same status
- **WHEN** two operators submit changes based on the same previous order status
- **THEN** at most one change based on that previous status succeeds and the other receives a stale-state response

#### Scenario: Duplicate submission
- **WHEN** an operator repeats a previously applied request based on the old status
- **THEN** the repeat does not create another history entry or advance the order again

### Requirement: Show the customer the current order status
The authenticated customer SHALL see the current order status on their own order list and detail page. The customer view SHALL omit transition timestamps, correction reasons, and internal history.

#### Scenario: Customer views a fulfilled order
- **WHEN** the owner opens an order whose current status is sourcing, out for delivery, or delivered
- **THEN** the current status is shown in Persian without per-stage times

#### Scenario: Customer views a corrected order
- **WHEN** the owner opens an order after a correction
- **THEN** the corrected current status is shown without the internal correction reason or history

### Requirement: Provide a staff fulfillment workspace
The back-office order list SHALL allow filtering by fulfillment status, and order detail SHALL show available actions and the complete fulfillment history to active staff and administrators.

#### Scenario: Staff inspect an order
- **WHEN** authorized staff open a paid order's detail page
- **THEN** they see its current status, eligible next or correction action, and transition history with reasons, actors, and times

#### Scenario: Staff filter operational orders
- **WHEN** staff select a fulfillment status on the order list
- **THEN** only matching orders appear and existing search, payment, and delivery-date filters continue to work
