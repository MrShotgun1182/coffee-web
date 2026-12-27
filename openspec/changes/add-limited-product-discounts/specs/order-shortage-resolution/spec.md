# Spec Delta

## ADDED Requirements

### Requirement: Preserve savings on short deliveries

The system SHALL reduce regular units first, preserve the greatest available savings on retained quantities and return unused discounted quantities through the agreed shortage workflow.

#### Scenario: Partial supply

- **WHEN** six of ten boxes were promotional and seven are supplied
- **THEN** retain six promotional and one regular box

#### Scenario: Further reduction

- **WHEN** the retained quantity falls to four
- **THEN** retain four promoted boxes, return two to both limits and reconcile the refund and whole points once using saved prices
