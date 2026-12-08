# Storefront Homepage

## ADDED Requirements

### Requirement: Compact homepage shopping entry

The homepage and catalog SHALL share a compact Persian header with readable navigation and keyboard focus. The homepage SHALL present a shortened café hero and three labeled category links with thumbnails.

#### Scenario: Visitor browses the homepage
- **WHEN** a visitor opens the homepage on desktop
- **THEN** the compact introduction and categories appear above the live product preview when products are available
- **AND** the catalog action and category links lead to the existing catalog routes

#### Scenario: Visitor uses a narrow viewport
- **WHEN** the visitor opens the homepage at a narrow width
- **THEN** the header, hero, categories, and products reflow without horizontal page scrolling

### Requirement: Live homepage product preview

The homepage SHALL display up to four visible orderable products with their image or fallback, name, price per selling unit, and details link.

#### Scenario: Catalog has no visible orderable products
- **WHEN** no visible products are orderable
- **THEN** the homepage omits the product preview
