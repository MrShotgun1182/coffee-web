## Context

The MVP in documents/srs.md (CAT-01, CAT-02) has shared product management and a single staff role. The current storefront uses ProductDetailView → ProductListView with a compare query parameter → ProductComparisonView with two UUIDs. Selection survives search and category links. The recent unify-product-cards change moved selection outside cards. This proposal supersedes only that chooser behavior. Preserve card reuse, comparison rendering and the URL name catalog:compare.

## Goals / Non-Goals

A support editor can answer “what should someone looking at this item compare it with?” in one product edit. A visitor sees a specific name before navigating. No card redesign, new recommendation engine, comparison basket, ranking, changes to order eligibility or staff role expansion. No relation to the customer product suggestion inbox or coffee guide.

## Decisions

### 1. Who controls the direction?

One optional outgoing link, any number incoming. Staff may choose A → B and B → A separately. Never traverse a second edge. This makes reciprocal choices and longer cycles harmless. A symmetric pair would overwrite independent merchandising decisions. A ranked collection would put the second decision back on the visitor.

Use a separate catalog model ProductComparisonSuggestion with a OneToOneField source and ForeignKey target, both referencing ProductModel by UUID with CASCADE on the link, distinct reverse names and a database check source_id != target_id. Absence of a row means none. Index target and rely on source uniqueness. Use a fresh UUID revision on each assignment for stale-write detection. Neither FK cascades from the link into a product. Respect existing product deletion protection. Do not copy prices, descriptions or customer data. A nullable field on ProductModel is simpler but would couple this staff-only assignment to unrelated full-row saves. Keep the relation out of shared catalog/forms.py ProductForm and ProductAdmin. No implicit many-to-many save.

### 2. When is a comparison useful?

Use one catalog policy, shared by detail, pair validation, staff status and candidate queries. The repository's PUBLIC_CATEGORY checks both category levels. ProductModel.can_order combines the active and orderable flags. There is no separate warehouse quantity check in this policy.

| Source | Target | Staff status | Detail action | Direct pair |
| --- | --- | --- | --- | --- |
| Public, even unavailable | Public and orderable, selected | Visible | Named link | 200 |
| Public | None | Unconfigured | None | 302 for a distinct public pair |
| Public | Public but unavailable | Paused | None | 302 |
| Hidden | Assigned | Paused | Source 404 | 404 |
| Public | Hidden | Paused | None | 404 |
| Public | Deleted | Unconfigured | None | 404 for old UUID |

Invalid identifiers and equal IDs take priority over redirects. A source may need an alternative precisely when unavailable. The destination should be actionable. A depleted offer only changes pricing. Changes to visibility are evaluated on each request without erasing the link. Restoring eligibility reactivates it. Prioritize the same leaf for relevance but allow a different category with warning because useful substitutes can be in separate leaves. Show actual selling units and avoid implied price normalization.

### 3. How does support edit safely?

In apps/back_office/product_forms.py extend StaffProductForm only. In product_form.html avoid rendering the field twice in the generic loop. Use an RTL section labeled «پیشنهاد مقایسه» with current choice, reason if paused and an explicit clear action. Distinguish temporary search text from committed selection. Keep the control keyboard accessible, restore focus on clear and announce results. Provide exact SKU entry without JavaScript, resolving it server-side to the unique current UUID. JavaScript selections carry UUIDs. Reject conflicting modes. Never bind by display name.

Use a separate GET lookup alongside the back_office:products route with active_staff_required and never_cache. Trim and bound input, require a nonempty search, order exact SKU first, then same leaf, name and UUID. Return 20 results per page plus a next indicator. Same-leaf priority applies within each SKU match tier. Escape labels, reject malformed paging, ignore stale responses and expose retry. A source category change refreshes ranking and warning without silently changing the selected UUID. Use select_related for the list status, including target category and parent. Do not add a per-row query.

ProductFormView already calls LockCategoryHierarchyRepository inside transaction.atomic. Keep that lock order. On explicit mutation re-read the current mapping, compare the posted original revision (including an empty-state marker), lock affected product rows in stable UUID order, and validate visibility and flags again. Reject duplicate POST parameters, unsupported actions and forged IDs. An unchanged choice is a no-op even if paused. An omitted field is never clear. If a changed assignment conflicts, fail the whole submission and show the latest choice before retry. Validate before file writes. Save the link after the product gets persisted, inside the existing product/gallery transaction. Reuse DeleteUnusedImages on failures and distinguish relation errors from duplicate SKU errors. Preserve existing concurrent-edit behavior for unrelated fields.

### 4. Can a URL bypass curation?

Use the current /products/compare/<first>/<second>/ route. Resolve both public products before checking the directed relationship. Render the exact matching pair only. For a stale but public pair send HTTP 302 to the first detail page and show «این مقایسه دیگر در دسترس نیست.» once through the existing messages area. Do not permanently cache redirects or share customer-specific page data. Never trust a client-supplied target, including an alternate query parameter. No new public lookup endpoint.

On details use a single bounded target read, display «مقایسه با …» with escaped name and enough brand or unit context for similar names. Keep this link outside the ordering form and available for unavailable sources. Remove first-product lookup and context in ProductListView, comparison branches in product_list.html, hidden input in search.html and obsolete chooser CSS. Normalize legacy listing URLs before rendering via a temporary redirect dropping all compare values, preserving other query values and encoding without following external destinations. This also cleans request.get_full_path used for sign-in and favorite returns. Keep category, search, discount and empty-result navigation working.

Reuse compare.html, product_card.html, mark_offers, mark_favorites and card_context. Add visible source and store-suggestion labels outside cards. Keep source first in RTL and DOM order. Preserve gallery fallback, sparse descriptions, custom attributes, minimums and live per-user offer limits. Use normal links and existing reduced-motion preferences. No nested actions.

## Risks / Trade-offs

- Some existing shared links will stop rendering a pair. A neutral redirect for public items preserves context without endorsing an unselected product.
- The legacy showcase fingerprint excludes recommendation rows. Update catalog/management/legacy_showcase.py obsolete_products to skip incoming and outgoing endpoints before pruning. Keep existing fingerprints intact.
- Existing direct-pair fixtures in catalog/tests/test_compare.py, catalog/tests/test_favorites.py and back_office/tests/test_products.py need explicit mappings. Keep negative coverage for forged pairs. Do not weaken unrelated expectations.
- Hidden products may remain visible in staff data. Apply staff permissions to lookup and writes independently, and test that public HTML and error paths never reveal hidden names, UUIDs or images.

## Migration Plan

1. Ship the additive migration after the current catalog head (0010_offer_revision at review), maintenance protections and staff tooling first. No data migration or arbitrary assignment. Verify existing products and gallery saves. Use a staging catalog for rehearsals.
2. While manual comparison still works, label staff status as projected visibility and have support prepare and review a first set of pairs. Confirm at least one visible assignment and the intended coverage of priority products before the storefront switch. Record unassigned products as intentional gaps. Do not edit production data as part of this proposal.
3. Ship the storefront switch, templates and static assets together. Verify guest, customer and staff paths, including a paused target and a stale URL. No permanent feature flag needed.
4. Roll back storefront code and assets first if comparison breaks. Keep the additive table and staff data. Before rolling back staff code, suspend legacy pruning and product deletion by versions unaware of the table. Export mappings before considering destructive schema reversal.

## Open Questions

None blocking. The direction, eligibility rules, fallback and rollout above are proposed defaults for review. Merchandising chooses actual product pairs.
