# catalog-products Specification

## Purpose

Define how administrators manage products and how customers browse their prices, images, availability and ordering options.

## Requirements

### Requirement: Second-generation product detail presentation
Product detail pages SHALL present the approved second-generation Persian RTL storefront layout while preserving price, quantity, availability and cart behavior.

#### Scenario: Buyer views product on desktop
- **WHEN** an orderable product detail opens on a wide screen
- **THEN** its main image is left of its title, price and compact ordering controls
- **AND** optional brand and description appear only when present

#### Scenario: Buyer views product on phone
- **WHEN** the viewport is narrow
- **THEN** the title precedes the image, the thumbnails follow the image, and ordering controls follow the gallery

#### Scenario: Buyer selects another product photo
- **WHEN** a product has multiple photos and the buyer selects a thumbnail
- **THEN** the main photo and its accessible description update without navigating away
- **AND** a product with one or no photo remains usable

#### Scenario: Buyer changes quantity
- **WHEN** the buyer increases or decreases the quantity
- **THEN** the existing minimum, step, exact subtotal and cart submission rules continue to apply

### Requirement: Product administration and assignment

The system SHALL allow administrators to manage product details, unique SKU, category, price, quantity settings, availability flags, and images. A product SHALL be assigned only to a category with no children.

#### Scenario: An administrator assigns a product

- **WHEN** an administrator saves a product with a valid leaf category
- **THEN** the system persists that assignment

#### Scenario: A category change would invalidate an assignment

- **WHEN** an administrator assigns a product to a category with children, or adds or moves a child under a category with products
- **THEN** the system rejects the change

### Requirement: Selling unit and toman price

The system SHALL store and show the product price in toman per selling unit. A quantity SHALL be valid when it is at least the minimum and differs from the minimum by a whole number of steps. For pieces and packs, quantity SHALL also be a whole number.

#### Scenario: Fractional quantities for a weight-based product

- **WHEN** a product has a minimum of 0.500 kg and a step of 0.250 kg
- **THEN** quantities of 0.500, 0.750, and 1.000 kg are valid, while 0.600 kg is invalid

#### Scenario: Quantity for a pack

- **WHEN** a product is sold by the pack
- **THEN** its price applies to one pack and fractional pack quantities are invalid

### Requirement: Product image gallery

A product MAY have no images. A gallery with one or more images SHALL have exactly one primary image and a stable display order.

#### Scenario: Product has no image

- **WHEN** an administrator saves a product with an empty gallery
- **THEN** the system accepts it and public pages show an image placeholder

#### Scenario: Image selection is invalid

- **WHEN** a nonempty gallery has no primary image or more than one selected primary image
- **THEN** the system rejects the submission without changing the saved gallery

#### Scenario: Replace the primary

- **WHEN** an administrator selects a different primary and leaves exactly one primary in the submitted gallery
- **THEN** the system saves the replacement and uses it in the public listing

### Requirement: Public browsing and orderability

The system SHALL show product listing and details without login when the category and its parent, if any, are active. It SHALL show an unavailable label unless both the active and orderable flags are true.

#### Scenario: Browse while signed out

- **WHEN** an anonymous visitor opens the product list or details for a visible category
- **THEN** the system shows the product and its price, including an unavailable label when either product flag is false

#### Scenario: A product belongs to a hidden category

- **WHEN** the category or its parent is inactive
- **THEN** the product is absent from the public list and its direct detail URL does not expose it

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

### Requirement: Responsive product ordering
Product detail pages SHALL present Persian RTL gallery, price and order controls in the approved responsive layouts.

#### Scenario: Buyer changes quantity
- **WHEN** a buyer opens an orderable product
- **THEN** quantity starts at its minimum with decrement disabled
- **AND** increment and decrement follow the product step and update the amount, without visible minimum or step instructions

#### Scenario: Buyer uses a phone
- **WHEN** the viewport is narrow
- **THEN** title and price precede the photo, quantity, subtotal and cart action

### Requirement: Product attributes
Staff SHALL define inherited fields and custom product pairs.

#### Scenario: Product in a subcategory
- **WHEN** a leaf is selected
- **THEN** its fields and parent fields appear alongside independent custom entries

#### Scenario: Public display
- **WHEN** viewing details or comparing items
- **THEN** only populated applicable attributes and product-specific pairs appear

### Requirement: Demo specifications
Development seeds SHALL supply category and individual attributes on all demo products.

#### Scenario: Upgrade and repeat
- **WHEN** a developer runs seed_demo again
- **THEN** missing sample attributes are populated without duplicating entries or overwriting edited values

### Requirement: Compare products
Customers SHALL be able to select two distinct public products and view independent cards side by side at all widths.

#### Scenario: Sparse data
- **WHEN** only one product has a description
- **THEN** only that card shows it and each orderable item has its own cart action

#### Scenario: Invalid pair
- **WHEN** an item is hidden or duplicated
- **THEN** the comparison returns 404
