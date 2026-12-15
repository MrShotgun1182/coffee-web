# coffee-discovery Specification

## Purpose

Help visitors compare drinks through filters, taste profiles and approximate serving information.

## Requirements

### Requirement: Combined directory filtering
The guide SHALL combine hot/cold and milk/no-milk choices with the existing normalized search and announce results.

#### Scenario: Cold chocolate drink
- **WHEN** a visitor searches for MOCHA, selects cold and with milk
- **THEN** only Iced Mocha remains

#### Scenario: Empty selection recovery
- **WHEN** a visitor selects without milk in that search and clears the empty result
- **THEN** all 16 drinks return and focus moves to search

#### Scenario: No scripts
- **WHEN** scripts are disabled
- **THEN** all 16 links work without inert controls

### Requirement: Comparable serving profiles
Each detail page SHALL include a unique title and meta description, five readable ratings out of ten, chocolate presence, preparation time, caffeine and energy estimates with units and serving assumptions.

#### Scenario: Cold brew
- **WHEN** a visitor opens cold brew
- **THEN** the time includes overnight extraction and the milk rating is zero

#### Scenario: Compare shots
- **WHEN** a visitor compares single and double espresso
- **THEN** the larger dose has a higher caffeine estimate without implying twice the bitterness

### Requirement: Readable diagrams
Each profile SHALL depict its labeled ingredients in an appropriate cup or glass without relying on color alone.

#### Scenario: Narrow screen
- **WHEN** a visitor opens an iced drink at 375px
- **THEN** the glass, labels and recipe remain readable without horizontal scrolling
