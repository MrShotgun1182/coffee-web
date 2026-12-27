# Coffee Origins

## Purpose

Help visitors explore coffee-growing regions and find related orderable coffees through the Persian storefront.

## Requirements

### Requirement: Public origin exploration
The storefront SHALL provide a public RTL world map at /coffee-origins/ with selectable countries, labeled coffee bean markers and a synchronized profile. Initial coverage SHALL include Ethiopia, Brazil, Colombia and Kenya.

#### Scenario: First visit
- **WHEN** a visitor opens the initial explorer without a country
- **THEN** Ethiopia is selected and its photo, Persian and English names, typical tasting notes, elevation range in meters, processing methods and related products appear

#### Scenario: Visitor changes countries
- **WHEN** a visitor hovers or focuses a marker
- **THEN** the country name is visible without changing selection
- **WHEN** the visitor activates a country shape, marker or equivalent country link
- **THEN** the selected highlight, profile, products and shareable country URL agree and the enhanced map smoothly focuses on that country

#### Scenario: Direct navigation and history
- **WHEN** a visitor opens a published country URL or navigates back to it
- **THEN** that country and its matching profile are restored

#### Scenario: Missing country
- **WHEN** the requested code is unknown or unpublished
- **THEN** the page selects published Ethiopia or the first published country, or shows a Persian unavailable message if none exist

### Requirement: Accessible map controls
The explorer SHALL support touch, keyboard and pointer selection, visible focus, announced selection, zoom in, zoom out and reset. It SHALL respect reduced motion and provide country navigation without JavaScript.

#### Scenario: Narrow viewport
- **WHEN** a visitor uses a phone
- **THEN** all countries are reachable through separate labeled controls and the profile stacks below the map without page overflow

#### Scenario: Reduced motion and reset
- **WHEN** a keyboard user with reduced motion selects a country and resets zoom
- **THEN** the world view returns without animation, selection persists and focus remains usable

#### Scenario: Scripts unavailable
- **WHEN** a visitor follows a country link without JavaScript
- **THEN** the server renders the corresponding profile and eligible product links

### Requirement: Manageable origins and products
Authorized catalog administrators SHALL be able to edit, publish and unpublish profiles and associate zero or more origins per product. The explorer SHALL list only linked, catalog-visible, active and orderable products.

#### Scenario: Blend belongs to two countries
- **WHEN** an administrator associates an eligible blend with Brazil and Colombia
- **THEN** each profile offers that blend once and links to its existing product detail page

#### Scenario: Multiple matching products
- **WHEN** more than one product qualifies
- **THEN** the profile previews a product and provides a country-specific action revealing all eligible matches

#### Scenario: Last eligible product becomes unavailable
- **WHEN** the last matching product becomes inactive, hidden or unorderable
- **THEN** the next profile request retains the educational content with an explicit empty state and no stale purchase link

#### Scenario: Invalid profile
- **WHEN** an administrator submits a negative elevation or a minimum above the maximum
- **THEN** validation rejects the update without changing the published profile
