# back-office-dashboard Specification

## Purpose

Give Coffee Web support staff a dedicated workspace for monitoring registered order activity.

## Requirements

### Requirement: Restrict back-office access to active staff

The dashboard at `/back-office/` SHALL require an authenticated active account with `is_staff=True`.

#### Scenario: An active staff user opens the dashboard

- **WHEN** an active staff user opens the dashboard
- **THEN** the dashboard is rendered under that user's session

#### Scenario: A visitor opens the dashboard without signing in

- **WHEN** an unauthenticated visitor opens the dashboard
- **THEN** the application redirects to the existing sign-in page with the dashboard as the return destination

#### Scenario: An ineligible authenticated user requests the dashboard

- **WHEN** the current authenticated account lacks staff access or is inactive
- **THEN** it receives HTTP 403 without dashboard data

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

### Requirement: Report registered order activity

The dashboard SHALL show today's registered order count, today's total registered order value in toman, and the total count of orders awaiting payment across all dates. It SHALL show each day's registered order count and registered order value across seven calendar days ending today, using Asia/Tehran day boundaries. Values SHALL be computed from persisted order totals and cover all registered orders regardless of payment status. The value labels SHALL identify registered order value.

#### Scenario: Daily order summaries use Tehran calendar days

- **WHEN** orders are registered on either side of midnight in Tehran
- **THEN** each order contributes to the count and value for its local registration day
- **AND** the charts cover seven consecutive calendar days with zero values for days without orders
- **AND** the charts expose equivalent values to assistive technology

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
