# catalog-categories Specification

## Purpose

Define the two-level catalog hierarchy, its administration, and the rules that downstream product features use to classify and display products.

## Requirements

### Requirement: Category administration

The system SHALL allow authorized administrators to create and edit categories with a name, optional parent, display order, and active state. Each category SHALL have a stable UUID. Ordering SHALL apply among categories that share a parent, including root categories.

#### Scenario: An administrator manages categories

- **WHEN** an authorized administrator creates a root category and a child, then updates their names, display order, or active state
- **THEN** the system persists the changes and preserves each category's UUID

#### Scenario: A customer accesses category administration

- **WHEN** a customer attempts to use category administration
- **THEN** the system denies access to administrative functions

### Requirement: At most two hierarchy levels

A category SHALL be either a root or a direct child of a root. The system SHALL reject creations and moves that violate this invariant, including self-parenting and cyclic relationships.

#### Scenario: An administrator tries to create a third level

- **WHEN** an administrator chooses an existing child as the parent of a new or existing category
- **THEN** the system rejects the change and preserves the existing hierarchy

#### Scenario: An administrator tries to move a root that has children

- **WHEN** an administrator chooses another root as the parent of a root that already has children
- **THEN** the system rejects the move because it would create a third level

#### Scenario: An administrator moves a leaf between roots

- **WHEN** an administrator moves a child without children under a different root
- **THEN** the system saves the new parent

#### Scenario: An administrator tries to create a cycle

- **WHEN** an administrator chooses the category itself or one of its descendants as its parent
- **THEN** the system rejects the change

### Requirement: Effective customer visibility

A root category SHALL be visible to customers only while it is active. A child category SHALL be visible to customers only while both the child and its parent are active. Changing the parent's state SHALL preserve each child's own active state.

#### Scenario: Deactivate and reactivate a parent

- **WHEN** an administrator deactivates a root with active and inactive children and later reactivates it
- **THEN** all children are hidden while the root is inactive and only the active children become visible after reactivation

### Requirement: Leaf category eligibility for product assignment

A category SHALL be eligible for product assignment only while it has no children. Inactive children SHALL count as children when determining whether a parent is a leaf.

#### Scenario: Classify available assignment targets

- **WHEN** the catalog evaluates a root without children, a root with children, and a child
- **THEN** the childless root and the child satisfy the leaf requirement and the root with children does not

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

### Requirement: Populated storefront navigation
Storefront shortcuts, the directory and product filters SHALL omit branches without a public product. The listing SHALL combine a photographic search banner, illustrated navigation and a result count.

#### Scenario: Last product leaves a branch
- **WHEN** no product remains directly or under an active child
- **THEN** the branch disappears from public navigation and remains editable by staff

#### Scenario: Development catalog
- **WHEN** seed_demo --catalog-only runs twice after migration
- **THEN** representative products span all ten default roots without duplicate products, images or customer creation

### Requirement: Continuous shopping across categories
The product list SHALL keep all populated root links available alongside the current root's children, highlight both active levels, and provide a mobile picker and sticky navigation.

#### Scenario: Switch after adding a product
- **WHEN** an authenticated customer adds coffee from a list and chooses dairy
- **THEN** the cart retains coffee, dairy replaces the previous filters and search, and the customer can add milk directly

#### Scenario: Weighted products
- **WHEN** a customer uses quick add on an orderable product
- **THEN** the first addition uses its minimum and subsequent additions use its quantity step under normal cart validation
