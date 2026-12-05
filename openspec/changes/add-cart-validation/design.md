# Design

## Context

Apply [add-cart](../add-cart/tasks.md) before this change. Its cart lines establish the unit price baseline at first add. The SRS defines a configurable minimum order and price revalidation. Checkout is a later consumer of the readiness result.

## Goals / Non-Goals

**Goals**

- Recompute cart issues from current catalog data and make each issue actionable.
- Provide a reusable server-side readiness calculation and use the same arithmetic as the cart.

**Non-Goals**

- Shipping calculations, automatic item removal, order or invoice snapshots, and checkout submission.

## Decisions

1. **Revalidate on read and for confirmation.** Read current category visibility, product availability flags, quantity rules, and price. Keep the line with a specific issue so customers can resolve it. Render an unavailable entry without a detail link when its category is hidden.
2. **Keep confirmation explicit.** Send the displayed unit price in an owner-scoped, CSRF-protected confirmation request. In the transaction, re-read the line and current price, reject stale values, and update the baseline only for a valid current price on a valid line. Reuse the cart mutation lock for changes to the same cart. Quantity edits keep the prior confirmation baseline.
3. **Calculate one orderable subtotal.** Count only lines with valid availability and quantity. Use current prices and the first change's half-up, per-line rounding. A valid line with a price change still contributes its current amount while keeping readiness blocked.
4. **Use the SRS minimum-order setting.** Persist `minimum_order_amount` as a typed, nonnegative whole-toman setting under existing admin access, with zero used when unset. Publish a ready flag, line issues, and monetary shortfall for rendering and later checkout integration. Checkout must evaluate readiness again at submission time.
5. **Keep remediation in the cart.** Use responsive cart controls for price acceptance, valid quantity corrections, and removal. Show why checkout readiness is blocked without adding an order or checkout endpoint in this change.

## Risks / Trade-offs

- Live price can change twice during review. A stale confirmation does not update the baseline.
- Removing an invalid line may cause a minimum-order shortfall. Compute both outcomes from the latest cart state after each write.

## Migration Plan

Use existing price baselines from the first change and add persistent minimum-order configuration if absent. Existing customers need no manual data changes. The default zero applies until an administrator enters a minimum.
