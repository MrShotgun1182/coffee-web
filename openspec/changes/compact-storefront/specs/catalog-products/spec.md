# Catalog Products

## ADDED Requirements

### Requirement: Compact responsive storefront product grid

The public catalog SHALL display compact cards with the primary image or placeholder, product name, price per selling unit, and unavailable status where applicable.

#### Scenario: Customer compares products on desktop
- **WHEN** the customer opens the public catalog on a wide viewport and four or more products are visible
- **THEN** four cards fit across beside the category navigation
- **AND** each card links to its product detail page

#### Scenario: Customer browses on a smaller viewport
- **WHEN** the viewport cannot accommodate the sidebar and wide grid
- **THEN** category links and cards reflow without horizontal page scrolling
- **AND** the current category and product metadata remain readable
