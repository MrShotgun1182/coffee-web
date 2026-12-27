# Origin Banner

## Purpose

Present a responsive homepage entry point to the interactive coffee origin explorer.

## Requirements

### Requirement: Responsive origin teaser
The homepage SHALL display a labeled map after the guide banner with a link to the origins explorer.

#### Scenario: Phone
- **WHEN** the viewport is at most 680 CSS pixels wide
- **THEN** the heading, map, copy and full-width link appear vertically in order

#### Scenario: Wider screen
- **WHEN** the viewport is wider than 680 CSS pixels
- **THEN** the map appears left of the copy and link
