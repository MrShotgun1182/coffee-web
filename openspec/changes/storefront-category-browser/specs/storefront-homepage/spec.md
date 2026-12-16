## MODIFIED Requirements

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

### Requirement: Compact homepage shopping entry

The homepage and catalog SHALL share a compact Persian header with readable navigation and keyboard focus. The homepage SHALL present a shortened café hero and dynamic labeled category links with icons.

#### Scenario: Visitor browses the homepage
- **WHEN** a visitor opens the homepage on desktop
- **THEN** the compact introduction and categories appear above the live product preview when products are available
- **AND** the catalog action and category links lead to the existing catalog routes

#### Scenario: Visitor uses a narrow viewport
- **WHEN** the visitor opens the homepage at a narrow width
- **THEN** the header, hero, categories, and products reflow without horizontal page scrolling
