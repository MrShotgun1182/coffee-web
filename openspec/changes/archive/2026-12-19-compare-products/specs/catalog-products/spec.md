## ADDED Requirements

### Requirement: Compare products
Customers SHALL be able to select two distinct public products and view independent cards side by side at all widths.

#### Scenario: Sparse data
- **WHEN** only one product has a description
- **THEN** only that card shows it and each orderable item has its own cart action

#### Scenario: Invalid pair
- **WHEN** an item is hidden or duplicated
- **THEN** the comparison returns 404
