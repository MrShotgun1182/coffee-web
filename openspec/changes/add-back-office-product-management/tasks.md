# Tasks

## 1. Access, navigation, and product list

- [ ] 1.1 Share the active-staff guard across dashboard and product routes, activate Products in the sidebar, and verify anonymous redirects, denied requests, and current navigation state on all product pages.
- [ ] 1.2 Implement the Persian list with name/SKU search and category filtering. Test combined filters, unavailable and hidden-category entries, displayed columns, and the empty state.

## 2. Product forms and persistence

- [ ] 2.1 Implement create and edit forms using catalog validation. Test SKU uniqueness, leaf-category assignment, price and quantity constraints, and unchanged database state for invalid submissions.
- [ ] 2.2 Save product flags and current prices to the shared catalog. Verify the default create flags, preserved edit values, storefront availability, and unchanged earlier order prices.
- [ ] 2.3 Implement image gallery editing with transaction-safe persistence. Test empty galleries, invalid uploads, rejected primary-image counts, primary replacement, and image ordering.

## 3. Integration verification

- [ ] 3.1 Run the existing back-office, catalog, cart, and checkout checks. Verify the sidebar, list, and forms at mobile, tablet, and desktop widths using the staff flow from navigation through storefront visibility.
