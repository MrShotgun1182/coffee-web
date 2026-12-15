# Tasks

## 1. Catalog data

- [ ] 1.1 Add the origin model, elevation validation, optional product links and migrations. Test existing unassigned products and blends.
- [ ] 1.2 Seed four reviewed profiles, document image and map licenses and configure permission-checked admin editing and publication.
- [ ] 1.3 Implement and test published country resolution and deduplicated orderable catalog queries including hidden categories and empty results.

## 2. Explorer

- [ ] 2.1 Add the public Django route, server-rendered country links, RTL profile, image fallback, product preview and all-matches action.
- [ ] 2.2 Build the local SVG map, markers, focus labels, synchronized selection, URL history and zoom controls with reduced-motion support.
- [ ] 2.3 Match references/origins.png using storefront typography and colors. Stack controls and profile at narrow widths.

## 3. Landing page

- [ ] 3.1 Add the independent illustrated section after the guide with a direct explorer link and no explorer scripts.
- [ ] 3.2 Test section placement and navigation for guests and customers with and without product previews.

## 4. Verification

- [ ] 4.1 Run Django checks, migration checks and catalog and homepage tests. Cover unpublished and invalid codes, missing assets and product eligibility changes.
- [ ] 4.2 Verify the landing-to-product journey at 360, 768 and 1440 pixels with touch, keyboard, history, zoom reset, reduced motion and JavaScript disabled.
- [ ] 4.3 Confirm existing shopping, guide and quiz navigation still works and no third-party map requests occur.
