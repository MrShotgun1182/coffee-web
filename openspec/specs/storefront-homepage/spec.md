# storefront-homepage Specification

## Purpose

Give Persian-speaking café customers a responsive entry point to browse the Coffee Web catalog by category and find their account or cart.

## Requirements

### Requirement: Homepage introduces the store and opens the catalog

The public homepage SHALL use Persian RTL content and present a single primary action to browse the catalog. Its visual hierarchy SHALL follow the selected reference through a warm palette, a prominent café photo, and ordered visible root icons and a link to the category directory.

#### Scenario: Visitor opens the homepage on desktop
- **WHEN** a visitor opens the homepage on a wide viewport
- **THEN** the header appears above an introduction on the right and café photography on the left
- **AND** the primary catalog action opens the existing public product list

#### Scenario: Visitor opens the homepage on mobile
- **WHEN** the viewport is too narrow for the desktop composition
- **THEN** the introduction, photography and category links reflow without horizontal scrolling or obscured content
- **AND** the primary action remains readable and operable

### Requirement: Category cards open the appropriate catalog view

The homepage SHALL offer clearly labeled category links for every visible root through the established catalog category filter.

#### Scenario: Customer follows a category link
- **WHEN** a visitor opens a homepage category link
- **THEN** the public catalog shows results for the mapped category and its active descendants under the existing filtering rules

### Requirement: Header routes and controls remain accessible

The homepage SHALL provide labeled navigation and visible keyboard focus. A visitor SHALL be able to reach sign-in before authentication and their account and cart after authentication.

#### Scenario: Guests and signed-in customers see relevant controls
- **WHEN** a guest or signed-in customer opens the homepage
- **THEN** the header offers their relevant navigation links with readable names and usable touch targets
- **AND** keyboard users can reach and activate the header, primary action and all category links in reading order

### Requirement: Homepage typography distinguishes headings from shopping controls

The Persian homepage SHALL use Estedad ExtraBold for the hero heading and category labels, and Vazirmatn for supporting text and controls. The heading font SHALL be available from the same origin.

#### Scenario: Visitor views the homepage
- **WHEN** a visitor opens the homepage on mobile, tablet, or desktop
- **THEN** the hero heading and category labels appear in Estedad at weight 800
- **AND** supporting copy, navigation, and the catalog button remain readable in Vazirmatn without horizontal scrolling

#### Scenario: The heading font cannot load
- **WHEN** the Estedad font file is unavailable
- **THEN** the heading and category labels remain visible in the fallback font stack

### Requirement: Compact homepage shopping entry

The homepage and catalog SHALL share a compact Persian header with readable navigation and keyboard focus. The homepage SHALL present a shortened café hero and dynamic labeled category links with icons.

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

### Requirement: Shared storefront navigation remains visible while scrolling

The shared storefront header SHALL stay at the top of the viewport during vertical scrolling on the homepage and product listing.

#### Scenario: Customer scrolls through products
- **WHEN** a customer scrolls a storefront page using the shared header
- **THEN** the header remains visible and its navigation stays operable

#### Scenario: Keyboard user moves to main content
- **WHEN** a user activates the skip link or navigates to content by keyboard
- **THEN** the active content is reachable and visible below the sticky header

### Requirement: Dedicated coffee origins section
The homepage SHALL display a distinct Persian origins section immediately after the coffee guide banner with a journey heading, short invitation, map illustration and a direct link to the public explorer. It SHALL preserve shopping, guide and quiz access without loading the interactive map bundle.

#### Scenario: Visitor discovers the map
- **WHEN** a guest or signed-in customer follows the section link
- **THEN** the explorer opens without authentication or an intermediate guide page

#### Scenario: Mobile visitor has no product preview
- **WHEN** no orderable products exist and the homepage is opened at 360 CSS pixels
- **THEN** the section remains visible with readable copy and a keyboard-accessible link without horizontal scrolling
