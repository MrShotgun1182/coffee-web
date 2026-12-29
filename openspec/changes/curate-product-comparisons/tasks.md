## 1. Data and lifecycle

- [x] 1.1 Add the catalog suggestion model, exports and additive migration. Test populated and empty databases, source uniqueness, self-link rejection at database level, many incoming links, explicit reciprocal pairs and no implicit links.
- [x] 1.2 Implement one eligibility policy for public category ancestry, target ordering flags, unavailable sources and one-hop resolution. Cover the decision table, category moves, expired offers and restored visibility.
- [x] 1.3 Protect both endpoints in legacy_showcase cleanup. Test repeated seeding, unrelated admin edits, SKU changes, protected deletion, allowed deletion from either end and recreation without reassignment.

## 2. Staff management

- [x] 2.1 Add permission, cache and query-bound tests for staff lookup. Implement paged name and SKU search, same-leaf preference, exact match ranking, stable ordering and distinct labels.
- [x] 2.2 Build the Persian create/edit picker and staff list status. Include no-JavaScript SKU entry, keyboard operation, cross-category warning, paused explanation, explicit clear, failed lookup retry and stale-response handling. Check list query counts with multiple targets.
- [x] 2.3 Integrate revision checks and locked validation in ProductFormView. Save product, suggestion and gallery atomically. Test missing inputs, explicit replacement and clearing, duplicate or forged values, invalid attributes, gallery rollback and file cleanup.
- [x] 2.4 Exercise anonymous, inactive, customer and active staff access, POST and CSRF enforcement, stale concurrent submissions and target deletion or deactivation during editing using PostgreSQL transaction tests.

## 3. Storefront

- [x] 3.1 Add failing cases for named direct navigation, no suggestion and unavailable sources. Replace the detail picker link, preserving visibility of source details, order forms and messages.
- [x] 3.2 Remove catalog selection state from the view, templates, search and chooser CSS. Test temporary canonical redirects for repeated or malformed compare parameters with category, discount and Persian search filters, including empty results and return paths.
- [x] 3.3 Enforce current directed pairs on GET and HEAD. Test valid, reverse, unassigned, replaced, cleared, hidden, deleted and identical identifiers. Verify redirect destination, single notice, absence of hidden metadata and no shared personalized cache.
- [x] 3.4 Label both sides outside shared cards. Retain specifications, gallery fallback, pricing, favorites and independent cart controls. Update the three direct-pair fixture suites listed in design.md and test guest sign-in and customer isolation.

## 4. Verification and handoff

- [x] 4.1 Run Django checks, migration drift and migration rehearsal, catalog, back-office, cart and account tests. Validate this change with the pinned OpenSpec CLI and review the diff.
- [x] 4.2 Verify the staff editor, listing, details and comparison in RTL at 320, 390, 768 and 1440 px. Check long similar names, mixed units, sparse data, keyboard, reduced motion, no JavaScript and narrow-screen overflow.
- [x] 4.3 Rehearse staged rollout and rollback with sample mappings. Document the coverage gate, maintenance safeguards, cache refresh, migration and restoration in the implementation handoff. Leave production publication to a separately authorized release.
