# staff-categories Specification

## Purpose

Staff manage the catalog hierarchy in the dashboard and assign products to subcategories.

## Requirements

### Requirement: Staff category management
The back office SHALL let active staff create and edit roots and subcategories and assign products only to subcategories.
#### Scenario: Organize products
- **WHEN** staff add a child under a root and open product creation from that child
- **THEN** the child is selected and the root filter includes products under it
#### Scenario: Invalid hierarchy
- **WHEN** a staff member submits a third category level or assigns a product to a root
- **THEN** the form rejects the request without changing data
