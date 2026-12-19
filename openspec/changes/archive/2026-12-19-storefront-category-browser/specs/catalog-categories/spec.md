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
