## ADDED Requirements

### Requirement: Default café hierarchy
A fresh installation SHALL include the ten roots and their children listed in the design. Existing products and administrator changes SHALL be preserved.

#### Scenario: Existing leaf contains products
- **WHEN** defaults are applied
- **THEN** the assigned leaf remains eligible and its products remain assigned

### Requirement: Visual category directory
The public RTL directory SHALL show a photo and direct child links per visible root with no inactive branches.

#### Scenario: A customer selects a child
- **WHEN** the child link opens
- **THEN** only public products of that UUID appear with sibling filters and a parent reset

#### Scenario: A customer selects a root
- **WHEN** a root is opened
- **THEN** its public products and visible descendants appear with an empty state when necessary

#### Scenario: Search
- **WHEN** a customer searches by product or category name
- **THEN** matching public results are available without exposing hidden branches
