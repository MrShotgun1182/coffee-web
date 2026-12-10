# catalog-products Specification

## Purpose

TBD - created by archiving change refresh-product-detail-v2. Update Purpose after archive.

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
