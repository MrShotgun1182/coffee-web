# product-favorites Specification

## Purpose

Let customers keep private product favorites across visits and retrieve them from their accounts.

## Requirements

### Requirement: Product controls
Every public product listing card and detail page SHALL expose a keyboard-accessible favorite control with a localized accessible name and a visual state distinguishable without color. Signed-in users SHALL see the saved state on each render.

#### Scenario: Save on a card
- **WHEN** a signed-in customer activates an unsaved product's heart in a filtered listing
- **THEN** the product is saved, the listing retains its filters and page, and the heart appears selected there and on opening the detail page
- **AND** the action leaves the cart and comparison selection unchanged

#### Scenario: Remove on the detail page
- **WHEN** a signed-in customer activates a saved product's heart on its detail page
- **THEN** it becomes unselected there and on reopening the listing and disappears from Favorites

#### Scenario: Save an unavailable item
- **WHEN** a customer saves a publicly visible product that cannot currently be ordered from its detail page
- **THEN** its listing card reflects the save and ordering remains disabled

### Requirement: Guest sign-in
The system SHALL direct guests to login from either control without writing favorites. Successful login SHALL return to the original safe local page without automatically saving.

#### Scenario: Guest uses a listing card
- **WHEN** a guest activates a card heart and signs in
- **THEN** the original listing query and page are restored and the account's existing favorites remain unchanged

#### Scenario: Guest uses product details
- **WHEN** a guest activates the detail heart
- **THEN** login opens with that product page as the return destination and abandoning login saves nothing

#### Scenario: Unsafe destination
- **WHEN** a visitor substitutes an external return URL
- **THEN** login ignores it and follows the normal safe fallback

### Requirement: Private persistent membership
The system SHALL persist one membership per account and product across sessions, restrict writes to the authenticated owner and reject unauthenticated or invalid changes.

#### Scenario: Retry and sign in again
- **WHEN** a customer submits the same save twice and signs in on another device
- **THEN** the product appears once and repeating a removal leaves it absent

#### Scenario: Separate accounts
- **WHEN** another customer views the same product or submits a removal naming the first customer
- **THEN** only their own membership is visible and the first customer's membership stays unchanged

#### Scenario: Session expires
- **WHEN** a customer submits a change after their session expires
- **THEN** the system requests login without changing any favorites

### Requirement: Account favorites
The authenticated account SHALL provide a private Favorites tab listing currently public saved products newest first with detail links and removal controls.

#### Scenario: Revisit a saved item
- **WHEN** a customer opens Favorites and follows a product link
- **THEN** the current product details appear with a selected heart

#### Scenario: Empty collection
- **WHEN** a customer removes the last visible favorite from the tab or has none
- **THEN** the tab displays an empty state and a link to browse products

#### Scenario: Product becomes private
- **WHEN** a saved product leaves the public catalog
- **THEN** Favorites omits it and direct save attempts disclose no product details
