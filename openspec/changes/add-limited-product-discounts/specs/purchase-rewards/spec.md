# Spec Delta

## ADDED Requirements

### Requirement: Exclusive benefit per portion

The system SHALL compare actual eligible opted-in point savings and promotional savings for identical quantities, apply only the greater, prefer rewards on ties and debit only redeemed points.

#### Scenario: Rewards win

- **WHEN** points save 15000 or 10000 against a 10000 offer
- **THEN** apply rewards alone and leave product quota unchanged

#### Scenario: Mixed

- **WHEN** three units save more through the product offer and two regular units qualify for points
- **THEN** hold only three and redeem points only for the other two within existing reward limits
