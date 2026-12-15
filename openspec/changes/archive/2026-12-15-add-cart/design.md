# Design

## Context

The public catalog uses product flags, category visibility, and quantity methods already available in the catalog app. The existing session login always redirects to the profile. A safe local return path is needed for guests who start from a product detail.

## Goals / Non-Goals

**Goals**

- Keep customer cart state durable across sessions and devices.
- Give product, cart, and future checkout code a shared money calculation.

**Non-Goals**

- A guest cart, automatic add replay, order creation, and readiness checks.

## Decisions

1. **Use a customer cart and product lines.** Use a database uniqueness constraint for one active cart per customer and one line per product within it. Store quantity as a decimal with the catalog's three-place precision. Store the unit price in whole toman when a line is first added so the validation change has a known baseline. Do not silently advance that baseline during later quantity changes or repeated adds.
2. **Serialize competing edits.** Resolve the cart from the authenticated account and lock the cart row during mutations. Use database uniqueness to handle simultaneous first creation. Validate the final merged or replacement quantity before saving and roll back invalid edits. Keep product eligibility and quantity validation anchored to the catalog rules.
3. **Use safe navigation and explicit writes.** Validate the post-login return target as a safe local URL and preserve it on a failed login attempt. Use the existing profile redirect by default. Keep cart endpoints owner-scoped and use CSRF-protected POST actions for changes. Make the new cart surface usable at mobile, tablet, and desktop widths.
4. **Calculate amounts using decimal arithmetic.** Use sufficient precision for supported unit prices and quantities. Round each product of unit price and quantity with half-up rounding, then sum whole-toman lines. Show the current catalog price for basic estimates. The readiness change owns stale-line explanations and eligible subtotal rules.

## Risks / Trade-offs

- A saved quantity may become invalid after a catalog change. Preserve the saved line and reject additional invalid changes so the customer can still remove it.
- Repeating the same add with a product-specific nonzero step offset can yield an invalid total. Return the error and keep the original amount so the customer can choose a valid replacement.
- A malicious return parameter could send a customer off-site. Validate navigation independently of form input and fall back to the existing profile route.

## Migration Plan

Add cart and line tables without changing existing orders, products, or accounts. No existing cart backfill is required.
