# Tasks

## 1. Design review

- [ ] 1.1 Show storefront-matched RTL previews for guest, saved and unsaved hearts on cards and product details plus empty and populated account favorites. Obtain approval before UI implementation.

## 2. Persistence and access

- [ ] 2.1 Add the membership model, uniqueness constraint, index and migration. Test duplicate saves and deletion.
- [ ] 2.2 Implement authenticated CSRF-protected save and remove actions with safe return paths. Test repeat submissions, expired sessions, hidden products and account isolation.
- [ ] 2.3 Add owner-specific membership queries and a paginated favorites query. Test visibility, ordering and bounded query counts.

## 3. Storefront and profile

- [ ] 3.1 Render accessible hearts on all listing cards including refreshed results and on detail pages. Preserve filters, cart and comparison behavior.
- [ ] 3.2 Link guest controls to login with encoded next. Test both entry points, cancellation, external URLs and return without a write.
- [ ] 3.3 Add the private Favorites tab, current product links, removal, failure feedback and empty state. Preserve orders as the default tab.

## 4. Verification

- [ ] 4.1 Verify cross-session persistence and both directions of card and detail synchronization. Run account, catalog and cart regression tests and migration checks.
- [ ] 4.2 Check keyboard navigation, focus, touch targets, unavailable items and RTL layouts on mobile, tablet and desktop with and without JavaScript.
