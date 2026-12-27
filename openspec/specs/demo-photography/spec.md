# Demo Photography

## Purpose

Keep development product photos reproducible and usable without network access.

## Requirements

### Requirement: Offline demo photography
Demo products SHALL use locally bundled images.

#### Scenario: New seed
- **WHEN** a seeded SKU has a photo
- **THEN** the seeder copies that photo into product media without network access

#### Scenario: Existing data
- **WHEN** a development operator refreshes photos
- **THEN** only matching seed identities with original primary image paths are switched
