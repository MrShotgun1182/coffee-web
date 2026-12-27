# Spec Delta

## Purpose

Limit the quantity sold at a promotional price while allowing continued regular sales.

## ADDED Requirements

### Requirement: Shared quantity offers

The system SHALL accept one product per offer, decimal rates from 1 through 99 percent, positive shared quota and optional positive per-customer quota in valid sale increments, with optional inclusive start and exclusive end in Tehran time.

#### Scenario: Weight

- **WHEN** a 12.5% offer covers 20 kg in 0.5 kg steps and a customer reserves 2.5 kg
- **THEN** 17.5 kg remains globally and a 3 kg customer allowance leaves 0.5 kg across later orders

#### Scenario: Schedule

- **WHEN** an enabled interval overlaps another for the same product
- **THEN** reject the change including on resume, allowing adjacent intervals

#### Scenario: Exhaustion

- **WHEN** held plus consumed quantity reaches the cap
- **THEN** remove the offer automatically and continue accepting any otherwise valid quantity at normal terms

#### Scenario: Release

- **WHEN** an allocation returns
- **THEN** restore both allowances exactly once and display the offer again only within its window while enabled
