# coffee-details Specification

## Purpose

Explain the taste, ingredients and preparation of each drink on a public, shareable page.

## Requirements

### Requirement: Public drink navigation
Every published directory card SHALL link to a unique public /coffees/<slug>/ page, with a return link and a drink-specific document title.

#### Scenario: Filtered keyboard navigation
- **WHEN** a signed-out visitor searches for موکا and activates the hot Mocha card with Enter
- **THEN** /coffees/mocha/ opens with موکا and Mocha and a link back to /coffees/

#### Scenario: Unknown drink
- **WHEN** a visitor requests a slug with no page or reserved route
- **THEN** the site returns HTTP 404

### Requirement: Complete profile
Every drink SHALL have an owner-reviewed responsive RTL layout with a matching photo, bilingual name, description, serving temperature, milk presence, labeled sweetness, bitterness and body, single-serving quantities, preparation steps, a practical tip and two distinct related drinks.

#### Scenario: Direct visit without scripts
- **WHEN** a visitor opens any of the 16 URLs without JavaScript
- **THEN** the full profile and working links to two other drinks are present without quiz results or login

#### Scenario: Distinguishable variants
- **WHEN** the visitor compares Mocha and Iced Mocha
- **THEN** their photos, serving temperatures and methods distinguish hot preparation from serving over ice

#### Scenario: Narrow screen
- **WHEN** a visitor reads the longest drink name at 375px
- **THEN** the title wraps, the recipe remains readable and flavor labels remain understandable without color
