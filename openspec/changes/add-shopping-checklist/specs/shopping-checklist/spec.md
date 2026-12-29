# Spec Delta

## Purpose

Give staff an accurate shared shopping list for café orders awaiting procurement.

## ADDED Requirements

### Requirement: Consolidated shopping quantities
The system SHALL restrict access to active staff and group paid ready-for-sourcing and sourcing items by product snapshot identity, unit and pack size, with café shares and an optional effective delivery date filter. It SHALL use the latest shortage decision, exclude cancellations and list substitutes separately.

#### Scenario: Three cafés buy coffee
- **WHEN** three eligible cafés request 2, 3 and 5 identical units
- **THEN** the list shows 10 units and each café's share

#### Scenario: Delivery changes
- **WHEN** an order has a coordinated delivery date
- **THEN** only that date matches its delivery filter

#### Scenario: Shortage
- **WHEN** a later resolution replaces part of an order
- **THEN** only retained quantities and agreed substitutes contribute

### Requirement: Shared completion
Staff SHALL be able to check and uncheck visible product groups across sessions without changing orders. Stale submissions SHALL be rejected. Later demand SHALL remain outstanding.

#### Scenario: New demand after purchase
- **WHEN** a checked group gains a new order
- **THEN** staff see the remaining quantity and the previous purchase is preserved

### Requirement: Responsive and printable list
The Persian RTL view SHALL show progress, a remaining-only filter, expandable café shares and an A4 print layout with check marks and notes.

#### Scenario: Printing
- **WHEN** staff print filtered results
- **THEN** the printout retains the filter and check state and omits navigation and controls
