# Catalog Products

## Purpose

Define how administrators manage products and how customers browse their prices, images, and availability.

## ADDED Requirements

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
