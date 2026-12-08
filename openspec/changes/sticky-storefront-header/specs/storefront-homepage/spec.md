# Storefront Homepage

## ADDED Requirements

### Requirement: Shared storefront navigation remains visible while scrolling

The shared storefront header SHALL stay at the top of the viewport during vertical scrolling on the homepage and product listing.

#### Scenario: Customer scrolls through products
- **WHEN** a customer scrolls a storefront page using the shared header
- **THEN** the header remains visible and its navigation stays operable

#### Scenario: Keyboard user moves to main content
- **WHEN** a user activates the skip link or navigates to content by keyboard
- **THEN** the active content is reachable and visible below the sticky header
