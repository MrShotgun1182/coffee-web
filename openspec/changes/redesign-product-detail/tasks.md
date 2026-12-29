## 1. Baseline and layout

- [ ] 1.1 Add detail fixtures for a discounted multi-image product, a sparse non-coffee item, an unavailable source, a hidden category and an eligible staff comparison.
- [ ] 1.2 Implement the approved RTL layout at 320, 390, 768 and 1440 pixels using the existing storefront shell and scoped detail styles.
- [ ] 1.3 Derive highlights and excerpt from existing data. Add independent native disclosures for populated specifications and description.

## 2. Interactions

- [ ] 2.1 Implement thumbnail, arrow and swipe navigation, synchronized accessible selection, image fallbacks and single-photo behavior.
- [ ] 2.2 Implement zoom with keyboard dismissal, focus return and scroll restoration.
- [ ] 2.3 Integrate the favorite overlay, guest return path, confirmed state, retry and named comparison link. Verify no interaction submits the wrong form.
- [ ] 2.4 Add press and transition feedback, keyboard focus styles, localized announcements and reduced-motion behavior.

## 3. Ordering

- [ ] 3.1 Verify quantity rules against server validation, including fractional and non-unit cases. Test exact totals below, at and above offer limits and without offers.
- [ ] 3.2 Connect quantity, unit, offer terms, subtotal and pending feedback to the existing order form. Cover double taps, rejection, back navigation and unavailable products.
- [ ] 3.3 Add the mobile sticky purchase state with a single input and submit path. Verify scrolling, safe areas, orientation changes, modal visibility and inline fallback.

## 4. Verification and handoff

- [ ] 4.1 Run catalog, cart and account regression tests and Django checks. Verify guest and signed-in paths, disabled JavaScript, expired deals and stale comparisons.
- [ ] 4.2 Capture all four widths and review against preview.png. Exercise touch, keyboard, reduced motion, long mixed-direction text and missing content.
- [ ] 4.3 Validate OpenSpec, review the final diff and document deployment, cache refresh, smoke checks and rollback in the implementation handoff.
