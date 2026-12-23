# Purchase Rewards

## Purpose

Allow controlled repeat-order discounts without assigning monetary value to competitive rankings.

## ADDED Requirements

### Requirement: Independent funded accrual
The system SHALL default monetary grants to disabled. Authorized staff SHALL configure a funded cap, earning rate, point value, eligible products and expiry before activation. Customers SHALL see their balance, expiry dates and history separately from league scores. Only paid and delivered eligible net merchandise SHALL earn points once within the reserved budget.

#### Scenario: Unfunded season
- **WHEN** a member earns league points while purchase rewards are disabled
- **THEN** no redeemable value is created and ordinary checkout remains unchanged

#### Scenario: Delivery confirmed twice
- **WHEN** a fully funded pilot order for 5,000,000 eligible toman is confirmed twice at one point per 100,000 toman
- **THEN** the account receives exactly 50 purchase points worth 25,000 toman at the pilot value

#### Scenario: Reversal after spending
- **WHEN** a return reverses previously redeemed points
- **THEN** the ledger records one adjustment and future earnings cover any deficit before further redemption without charging the customer cash

### Requirement: Bounded redemption
The system SHALL reserve unexpired points atomically for a subsequent order, enforce the published minimum and percentage ceiling, prohibit cash withdrawal, transfer and discount stacking, and show the same discounted total at checkout, payment and invoice. It SHALL release unused reservations on cancellation and preserve earned balances when new grants pause.

#### Scenario: Concurrent checkouts
- **WHEN** two attempts request the same remaining balance
- **THEN** only one reservation succeeds and the other receives an updated quote requiring confirmation

#### Scenario: Partial fulfillment
- **WHEN** a discounted item is unavailable
- **THEN** the customer receives only its net paid value as a monetary return and the allocated points are restored once
