# order-shortage-resolution Specification

## Purpose

Records customer-approved changes when ordered goods are unavailable, while preserving the original sale and tracking simple manual returns of money.

## Requirements

### Requirement: Record a shortage and customer agreement
Active staff and administrators SHALL record which ordered items or quantities are unavailable and the outcome of a telephone conversation before applying a shortage resolution. Shortages SHALL be reportable at any fulfillment stage, including after delivery.

#### Scenario: Customer accepts a partial order
- **WHEN** support records unavailable quantities and the customer's agreement to receive the remaining items
- **THEN** the order records the agreed final item quantities separately from the original purchased quantities

#### Scenario: Shortage discovered after delivery
- **WHEN** support reports a shortage on an order already marked delivered
- **THEN** support can record the customer's agreed outcome and the delivered status remains in the historical fulfillment record

#### Scenario: No recorded customer agreement
- **WHEN** staff try to resolve a shortage without recording the customer's decision
- **THEN** the system rejects the resolution and preserves the existing order outcome

### Requirement: Record customer-approved substitutes
Staff SHALL record a substitute only after telephone approval by the customer. Each substitute SHALL identify the item and quantity it replaces and have an agreed total no greater than the value of the replaced goods; a lower total contributes to the amount returned.

#### Scenario: Approved cheaper substitute
- **WHEN** a customer accepts a substitute worth less than the unavailable ordered goods
- **THEN** the final item list includes the substitute and the difference contributes to the manual return amount

#### Scenario: Reject a more expensive substitute
- **WHEN** staff propose a substitute worth more than the replaced goods
- **THEN** the system rejects it without charging the customer or changing the accepted outcome

### Requirement: Cancel an entire order after a shortage
Staff SHALL be able to record the customer's telephone decision to cancel the whole order. For a paid order, cancellation SHALL require a manual return of the entire paid amount. The original invoice and order snapshots SHALL remain available for audit.

#### Scenario: Customer declines the available items
- **WHEN** staff record the customer's choice to cancel the entire paid order
- **THEN** the order shows cancellation and the full paid amount as the amount to return

#### Scenario: Cancel after a reported delivery
- **WHEN** staff record a full cancellation after an earlier delivery status
- **THEN** the order records the cancellation separately and retains the earlier delivery and shortage history

### Requirement: Calculate and confirm the manual return
For a paid order, the system SHALL calculate the difference between the paid total and the accepted final goods, or the full paid total on cancellation. Staff SHALL confirm an off-site return by recording the amount actually returned. The system SHALL distinguish an outstanding return from a confirmed one and prevent the cumulative confirmed amount from exceeding the amount due.

#### Scenario: Support returns the difference
- **WHEN** support records the agreed final goods and later confirms returning the full calculated difference
- **THEN** the order shows the amount returned and that no return remains outstanding

#### Scenario: Return still outstanding
- **WHEN** staff record an outcome with a positive difference and have not confirmed a return
- **THEN** the difference stays visible to staff as outstanding and is not shown as paid back

#### Scenario: Invalid return amount or retry
- **WHEN** staff submit an amount exceeding the calculated remainder or retry the same confirmation
- **THEN** the system prevents an excess or duplicate confirmed return

### Requirement: Preserve original invoice and show the customer the outcome
The system SHALL keep the original paid invoice and purchased items unchanged. The owner SHALL be able to see the current order outcome, final goods, and confirmed returned amount, without access to internal telephone notes or other customers' orders.

#### Scenario: Customer checks an adjusted order
- **WHEN** the owner opens an order resolved with fewer or substituted items
- **THEN** the agreed goods, original paid total, and confirmed returned amount are shown separately

#### Scenario: Another customer requests the order
- **WHEN** a different customer requests the adjusted order or its refund details
- **THEN** access is denied

### Requirement: Keep changes and financial confirmations auditable
The system SHALL retain the actor and time for each shortage resolution, cancellation, and confirmed return. Concurrent or repeated staff submissions SHALL not silently overwrite an agreed outcome or create duplicate money returns.

#### Scenario: Competing staff edits
- **WHEN** two operators submit different resolutions based on the same prior state
- **THEN** only one succeeds and the other must review the updated order before submitting a new decision
