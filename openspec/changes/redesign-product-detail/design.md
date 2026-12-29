## Context

[Approved preview](preview.png) is the visual baseline. It shows different selected quantities to illustrate recalculation. Viewport width never determines quantity. The previous presentation and responsive ordering requirements disagree about mobile ordering. Both deltas now place the gallery first. Keep the existing requirement identifier for continuity.

## Goals / Non-Goals

Make the current catalog detail route useful for coffee, supplies and other categories. Preserve CAT-01 and CAT-02 in documents/srs.md, the shared storefront shell, staff curation, cart and offer rules. No fabricated reviews, variants, extra images, checkout changes or new content management fields.

## Decisions

1. Keep ProductDetailView and catalog/product_detail.html server rendered. Reuse product.gallery primary-first ordering, product.specifications, recommended_for, mark_favorites and mark_offers. Keep the existing no-cache policy. Use the actual unit quantity for the first fact and up to two short populated attributes in catalog order. Avoid duplicate facts. Keep long values in the complete specification list. Use a short excerpt of the supplied description and disclose its full text. Do not generate marketing copy.
2. Scope changes to landing/product-detail.css and product-detail.js. Use existing theme tokens, Vazirmatn and Estedad. Stack below 768px. Let names, Persian amounts, mixed-direction units and long comparison names wrap. Show specification rows in two columns when space permits. Keep native details and summary functional without animations.
3. Put the heart at the top left, the offer badge at the top right and zoom at the bottom left. Separate their click targets. Support reversible horizontal swipes while allowing vertical scroll. Keep thumbnails in sync with selection, preserve alt text and show a contained full-size image in a native modal dialog. Never auto-advance. Pause sticky controls while the dialog is open.
4. Use one order form, one quantity input and one submit handler. Observe an inline placeholder to pin the same controls after scrolling past them on phones. Reserve their height, account for the safe-area inset and restore inline layout on viewport changes. With no observer, keep the inline form. Preserve the current CSRF-protected POST and redirect behavior. Reset pending state on browser back navigation.
5. Keep exact monetary arithmetic and current offer eligibility. Audit the current whole-unit stepper against ProductModel.accepts_quantity and the server validator before adjusting the UI. Test fractional minimums and non-unit steps. Never silently round an invalid order or change backend business rules. If the current configuration cannot be represented, surface validation and document the discrepancy. For a sample 490,000 toman unit at 10% off with six eligible units, one costs 441,000, two cost 882,000 and seven cost 3,136,000 before any separate cart adjustments.
6. Reuse the favorite endpoint and its returned action and saved state. Keep forms separate. Provide short press, heart, number and disclosure transitions, suppress motion under prefers-reduced-motion and announce errors or state changes without relying on animation. Preserve the curated comparison notice after stale links.

## Risks / Trade-offs

The detail gallery and order form already have JavaScript. Extend their handlers instead of attaching competing listeners. Preserve full descriptions and sparse attributes even when the summary has fewer than three facts. Avoid duplicate IDs and repeated announcements. Check favorite and cart state separately for guests and members.

## Migration Plan

Release the matching template, view and static assets together after verification. Refresh cached CSS and JS. Roll back those files together if ordering or navigation regresses. No schema or configuration changes expected. This planning commit requires no deployment.

## Open Questions

None blocking implementation.
