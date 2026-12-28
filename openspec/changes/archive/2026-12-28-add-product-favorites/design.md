# Design

## Context

The public grid links each card to product details. The profile uses query-based tabs. Login already validates local next destinations in accounts/views/account_view.py. CAT-01 in documents/srs.md governs public visibility.

## Goals / Non-Goals

**Goals:** Keep bookmarks private, consistent across pages and usable without JavaScript.
**Non-Goals:** Guest storage, automatic saves on authentication, price snapshots and stock reservations.

## Decisions

- Add a catalog membership model with user and product foreign keys, creation time, cascading deletion and a unique pair constraint. Database persistence supports multiple devices. Use an owner and creation-time index for newest-first retrieval.
- Use explicit CSRF-protected save and remove POST operations scoped to request.user. Use get_or_create and scoped delete so a retried request cannot invert state. Resolve saves against the public queryset. Redirect to validated local browsing URLs after success. On failure retain confirmed state and show a localized error.
- Render one shared partial outside the card link and cart form. Use an outlined or filled heart, visible keyboard focus and a product-specific accessible name with pressed state. Guests receive a login link with the full browsing path encoded as next. Returning to a GET page avoids replaying a write after login.
- Annotate visible products with an owner-filtered Exists query to avoid per-card lookups. Apply the same logic to refreshed grids. Keep personalized fragments out of shared caches.
- Extend accounts/tabs.html with ?tab=favorites and update active-tab logic. Reuse public product data and pagination. Hidden products stay excluded while unpublished. Default profile visits still show orders.

## Risks / Trade-offs

- A guest needs one more click after login. This avoids saving to an unintended account.
- A heart inside a stretched card link can trigger navigation. Verify pointer and keyboard targets independently at all widths.

## Migration Plan

Apply the additive table migration before enabling the views. No backfill is required. Roll back views first and retain the table to preserve saved lists.

## Open Questions

None blocking. Review placement and visual states in previews before implementing the interface.
