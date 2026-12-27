# Design

## Context

SubmitCheckoutAction currently snapshots a single price. Rewards allocate whole-point value across eligible lines. A single average price loses the paid amount for individual units when procurement falls short.

## Goals / Non-Goals

Preserve exact quantities, amounts and customer consent across concurrent purchases. Keep procurement, campaign funding and ordinary order limits unchanged. No cart holds or group promotions.

## Decisions

### Offer and ledger

Use a product FK, decimal percentage, decimal quantities at catalog precision, optional timezone-aware bounds, pause flag and version. Serialize schedule changes on the product row. Compare half-open intervals with missing bounds treated as infinite. Ignore paused offers for overlap and recheck on resume. Include exhausted offers in overlap checks because capacity may return. Derive status on read so time boundaries need no manual updates.

Store immutable order-item portions with base price, quantity, unit, offer/version, percentage, gross, winning source, discount, points and net. Append quantity events keyed uniquely by allocation, business operation and transition. Derive held and net consumed totals under offer lock, indexed by offer and customer. Enforce positive quantities and nonnegative balances. Customer usage spans all orders for the offer. A copied offer starts a new ledger.

### Pricing

Use one Decimal service for catalog through invoice. Bound promotional quantity by requested quantity, global remainder and personal remainder, rounded down to a valid step. Validate minimum purchase on the whole line. Split gross using existing line rounding and assign the residual to the last portion. Round promotional savings half up to whole toman, capped at gross. A zero saving uses no quota.

For opted-in rewards compute the existing eligible quote subject to balance, minimum, expiry and percentage ceiling. Allocate actual toman proportionally to eligible portions with stable largest-remainder ties by SKU and portion. Compare on identical quantities. Exclude product winners from redemption and recompute feasible whole points on remaining portions, respecting original eligibility and the minimum payable amount. Recheck winners after rounding before signing. Keep product-only and rewards-only alternatives when comparing feasible splits to avoid reducing savings through rounding. Prefer rewards on equal savings. Persist allocations so refunds never depend on today's prices.

### Transaction boundaries

Extend the signed review fingerprint with offer identity, price breakdown, points and payable amount. Within the checkout transaction reuse the attempt key and cart lock, lock affected products and offers in stable ID order before reward balances, expire overdue holds and reprice. A changed allocation or total requires fresh confirmation with no writes to the order or balances. Commit portions, holds and reward debits together. Repeat submissions return the same order.

Use the same order, offer and reward lock order for payment, expiry and corrections. Check server time under lock. A periodic worker processes overdue orders each minute with a synchronous deadline check on reads and writes. Closing an unpaid attempt releases all benefits once and requires fresh checkout. Never accept payment against released prices. Preserve timely pending reviews past cutoff. Keep the existing pre-order reward quote lifetime distinct from the submitted order hold.

### Adjustments and reporting

Consume undiscounted quantities first on shortage, then lower savings per unit first. Reconcile cumulative retained amounts against original portions and reverse only the difference since the last adjustment. Use the existing agreed replacement and refund flow. A substitute inherits no new promotion. Return unused original quota and restore whole reward points under existing rules. Aggregate retained paid portions for sales and savings, separating holds and refunds.

## Risks / Trade-offs

- Popular products serialize checkout. Keep locks short and test competing transactions with PostgreSQL.
- A delayed worker can leave stale badges. Exclude overdue holds at query time and reconcile under lock.
- Monitor ledger drift and failed expiry runs. Reconcile against frozen order quantities before correcting any discrepancy.

## Migration Plan

Deploy additive tables and indexes first. Read legacy orders through their existing path. Start expiry processing before enabling staff creation. Roll back by disabling new offers while continuing settlement for existing orders. Preserve ledger and invoice data.

## Open Questions

None blocking implementation. Verify rounding, deadlines and partial refunds against the examples before rollout.
