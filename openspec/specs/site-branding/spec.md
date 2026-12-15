# site-branding Specification

## Purpose

Keep the Coffee House name and visual identity consistent across the storefront and staff interface.

## Requirements

### Requirement: Display the Coffee House name consistently

Application-owned brand text SHALL display Coffee House in English and «کافی هاوس» in Persian on the storefront, customer account and ordering pages, back office, and Django administration. Page titles and any existing brand metadata SHALL use the new brand.

#### Scenario: Customer or staff opens a branded page

- **WHEN** a guest, customer, or staff member opens a page carrying the site name
- **THEN** the visible brand and browser title use the Coffee House name appropriate to the page language

### Requirement: Use the supplied logo

The storefront header, back-office brand area, and site favicon SHALL use artwork derived from the repository root `logo.png`. Brand images SHALL preserve their proportions, and linked brand elements SHALL expose an accessible name.

#### Scenario: The branding renders at supported widths

- **WHEN** a page is opened at a mobile, tablet, or desktop width
- **THEN** its brand image loads and fits the available layout
- **AND** the browser can load a favicon derived from the supplied image

### Requirement: Preserve existing application and deployment compatibility

The rebrand SHALL preserve existing routes, authentication behavior, and access to persisted data. Existing database and deployment identifiers SHALL remain compatible with current installations.

#### Scenario: An existing installation updates to the new brand

- **WHEN** an existing installation runs the updated application with its current configuration and data
- **THEN** its existing routes and records are still available
- **AND** the application renders the Coffee House branding
