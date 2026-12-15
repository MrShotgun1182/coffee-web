# Back-office Dashboard Delta

## MODIFIED Requirements

### Requirement: Provide a Persian dashboard shell

The dashboard SHALL show a Persian right-to-left interface with the current staff name and a responsive right-side navigation. The sidebar SHALL list Dashboard, Orders, Payments and Receipts, Products, Categories, Accounts, and Settings in that order. Dashboard, Orders, Payments and Receipts, and Products SHALL be navigable. The sidebar SHALL mark the current section. Categories, Accounts, and Settings SHALL be labeled as coming soon and non-interactive.

#### Scenario: Staff navigates on a narrow device
- **WHEN** staff opens the dashboard at a narrow viewport
- **THEN** the right sidebar is available through a labeled keyboard-accessible menu control and its layout fits the viewport

#### Scenario: Staff opens Products from the sidebar
- **WHEN** staff selects Products in the dashboard sidebar
- **THEN** the product list opens and Products is marked current on list, create, and edit pages

#### Scenario: Staff opens order and receipt workspaces
- **WHEN** staff selects Orders or Payments and Receipts in the sidebar
- **THEN** the corresponding list opens and the sidebar marks its section as current

### Requirement: Show the five newest orders

The dashboard SHALL display at most five orders sorted by registration timestamp descending with a stable tie breaker. Each read-only row SHALL display the order number, customer name, registration time in Tehran, total in toman, and current payment status in Persian.

#### Scenario: The dashboard has more than five orders
- **WHEN** more than five orders exist
- **THEN** the dashboard shows the five newest rows in newest-first order

#### Scenario: The dashboard has no orders
- **WHEN** no orders exist
- **THEN** the summaries and charts show zero values and the table shows a Persian empty state

#### Scenario: Staff have reviewed a recent receipt
- **WHEN** a recent order's receipt status becomes under review, rejected or approved
- **THEN** its row shows the corresponding Persian payment status
