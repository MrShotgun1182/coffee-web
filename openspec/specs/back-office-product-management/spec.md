# back-office-product-management Specification

## Purpose

Enable active support staff to browse and maintain the existing storefront catalog through the Persian back office.

## Requirements

### Requirement: Restrict product management to active staff

The system SHALL allow only authenticated active staff to list, create, and edit products in the back office, including direct submissions.

#### Scenario: An anonymous visitor requests product management

- **WHEN** an anonymous visitor opens a product management page
- **THEN** the system redirects to sign-in with the requested page as the return destination

#### Scenario: An ineligible account attempts a product operation

- **WHEN** a signed-in non-staff or inactive account requests a product page or submits a product form
- **THEN** the system returns HTTP 403 without disclosing product management data or changing the catalog

### Requirement: Find products in the back office

The system SHALL provide a Persian right-to-left list including products in hidden categories and products that are inactive or unavailable. Staff SHALL be able to search by name or SKU, filter by category, open the creation form, and open the edit form for each result.

#### Scenario: Staff combines search with the category filter

- **WHEN** staff enters a name or SKU query and selects a category
- **THEN** the list shows entries matching the query and belonging to the selected category
- **AND** each result shows name, SKU, category, price in toman, active status, orderable status, and an edit link

#### Scenario: No products match

- **WHEN** the current search and filter have no results
- **THEN** the system shows a Persian empty state

### Requirement: Create and edit catalog products

The system SHALL provide Persian forms for SKU, name, category, description, brand, selling unit, unit quantity, minimum order quantity, quantity step, selling price in toman, and the active and orderable flags. The forms SHALL apply existing catalog validation and save to the shared catalog.

#### Scenario: Staff creates a product with valid details

- **WHEN** staff submits valid product details with a unique SKU and a leaf category
- **THEN** the system saves the product and shows it in the back-office list

#### Scenario: Staff updates a product price

- **WHEN** staff saves a new valid price for an existing product
- **THEN** the current catalog price changes and previously registered order and invoice prices remain as recorded

#### Scenario: Staff submits invalid details

- **WHEN** staff submits a duplicate SKU, a category with children, or invalid unit, quantity, or price data
- **THEN** the form displays relevant validation errors in Persian without persisting the submission

### Requirement: Default new products to unavailable for ordering

The create form SHALL default the active flag to on and the orderable flag to off. Staff SHALL be able to set either flag on create or edit. The edit form SHALL load the saved flags.

#### Scenario: Staff saves a new product with default flags

- **WHEN** staff creates a product in a visible category without changing the flags
- **THEN** the product can appear in the storefront as unavailable for ordering

#### Scenario: Staff makes a product available

- **WHEN** staff saves a product in a visible category with both flags enabled
- **THEN** the product is eligible for ordering under the existing catalog rules

### Requirement: Manage the optional product image gallery

Staff SHALL be able to add, remove, reorder, and designate a primary product image on the product form. A gallery with images SHALL have exactly one primary image. Existing image validation SHALL apply.

#### Scenario: Staff saves without images

- **WHEN** staff submits a valid product with an empty gallery
- **THEN** the system saves the product and the storefront can use its existing image placeholder

#### Scenario: Staff submits an invalid gallery

- **WHEN** staff submits an invalid image or a nonempty gallery with zero or multiple primary images
- **THEN** the system displays a Persian validation error and leaves the saved product and gallery intact

#### Scenario: Staff replaces the primary image

- **WHEN** staff saves a valid gallery with a different primary image and a new display order
- **THEN** the system persists that primary image and display order for storefront use
