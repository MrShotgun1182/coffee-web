## ADDED Requirements
### Requirement: Shared product presentation
The storefront SHALL use one card for home, offers, listings, favorites, origins and comparison.

#### Scenario: An active offer
- **WHEN** a customer sees the same discounted item on multiple pages
- **THEN** the card shows the same price, unit and offer terms

#### Scenario: Unavailable item
- **WHEN** an item cannot be ordered
- **THEN** the card shows its status and omits the cart control

### Requirement: Card controls
Cards SHALL provide favorites and quantity controls without a comparison action and respect reduced motion.

#### Scenario: Customer adjusts an item
- **WHEN** a customer adds, increments or removes an orderable product
- **THEN** the card updates its quantity with feedback and shows removal at the minimum

#### Scenario: Customer saves an item
- **WHEN** the server confirms the change
- **THEN** the heart reflects the updated state with motion unless reduced motion is enabled
