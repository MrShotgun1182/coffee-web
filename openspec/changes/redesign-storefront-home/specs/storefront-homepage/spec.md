# Spec Delta

## Purpose

Give Persian-speaking café customers a responsive entry point to browse the Coffee Web catalog by category and find their account or cart.

## ADDED Requirements

### Requirement: Homepage introduces the store and opens the catalog

The public homepage SHALL use Persian RTL content and present a single primary action to browse the catalog. Its visual hierarchy SHALL follow the selected reference through a warm palette, a prominent café photo, and three photographic category links.

#### Scenario: Visitor opens the homepage on desktop
- **WHEN** a visitor opens the homepage on a wide viewport
- **THEN** the header appears above an introduction on the right and café photography on the left
- **AND** the primary catalog action opens the existing public product list

#### Scenario: Visitor opens the homepage on mobile
- **WHEN** the viewport is too narrow for the desktop composition
- **THEN** the introduction, photography and category links reflow without horizontal scrolling or obscured content
- **AND** the primary action remains readable and operable

### Requirement: Category cards open the appropriate catalog view

The homepage SHALL offer clearly labeled category links for coffee beans, ingredients, and café supplies through the established catalog category filter.

#### Scenario: Customer follows a category link
- **WHEN** a visitor opens a homepage category link
- **THEN** the public catalog shows results for the mapped category and its active descendants under the existing filtering rules

### Requirement: Header routes and controls remain accessible

The homepage SHALL provide labeled navigation and visible keyboard focus. A visitor SHALL be able to reach sign-in before authentication and their account and cart after authentication.

#### Scenario: Guests and signed-in customers see relevant controls
- **WHEN** a guest or signed-in customer opens the homepage
- **THEN** the header offers their relevant navigation links with readable names and usable touch targets
- **AND** keyboard users can reach and activate the header, primary action and all category links in reading order
