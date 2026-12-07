# Back-office Dashboard Delta

## MODIFIED Requirements

### Requirement: Provide a Persian dashboard shell

The dashboard SHALL show a Persian right-to-left interface with the current staff name and a responsive right-side navigation. The sidebar SHALL list Dashboard, Orders, Payments and Receipts, Products, Categories, Accounts, and Settings in that order. Dashboard and Products SHALL be navigable. The sidebar SHALL mark the current section. Orders, Payments and Receipts, Categories, Accounts, and Settings SHALL be labeled as coming soon and non-interactive.

#### Scenario: Staff navigates on a narrow device

- **WHEN** staff opens the dashboard at a narrow viewport
- **THEN** the right sidebar is available through a labeled keyboard-accessible menu control and its layout fits the viewport

#### Scenario: Staff opens Products from the sidebar

- **WHEN** staff selects Products in the dashboard sidebar
- **THEN** the product list opens and Products is marked current on list, create, and edit pages
