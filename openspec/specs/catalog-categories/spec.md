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
