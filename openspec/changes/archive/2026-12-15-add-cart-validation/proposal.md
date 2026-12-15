# Proposal

## Why

A saved cart can outlive a catalog price or availability decision. Customers need to understand and resolve changes before proceeding toward checkout.

## What Changes

- Detect price changes, unavailable products, hidden categories, and quantities invalidated by current catalog rules.
- Show the last confirmed price, current price, and difference. Require explicit acceptance of increases and decreases.
- Keep invalid lines visible, allow correction or removal, and exclude them from the orderable subtotal.
- Give administrators a configurable minimum order amount in whole toman, defaulting to zero.
- Report whether the cart is ready for checkout and show any amount shortfall. Customer cart editing remains available below the minimum.

## Capabilities

### New Capabilities

- `cart-readiness`: Catalog revalidation, price confirmation, minimum order policy, and checkout readiness.

### Modified Capabilities

None.

## Impact

Depends on implementation of [add-cart](../add-cart/proposal.md). Extends its cart display and uses its stored unit price baseline. Adds an admin setting and a readiness contract for a future checkout change. Order placement, addresses, delivery windows, and payment remain outside this change.
