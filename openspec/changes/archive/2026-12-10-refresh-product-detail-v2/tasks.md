## 1. Product detail V2
- [x] 1.1 Apply the approved desktop and mobile compositions with the shared storefront visual language.
- [x] 1.2 Implement accessible multi-image selection and graceful single/no-image states.
- [x] 1.3 Validate OpenSpec and syntax, run seven product tests with temporary SQLite settings, and commit and push the implementation.
- [ ] 1.4 Complete manual visual and interaction testing on mobile, tablet and desktop; run the full catalog/cart suite with PostgreSQL.

## Archive verification note
Archived at the user's request with task 1.4 open. Manual tests have not been performed. A local static preview showed no horizontal overflow at 390, 800 and 1440 px, but its product image asset did not load, so it is not an accepted visual check. The seven product tests passed using SQLite with the PostgreSQL-only category hierarchy lock disabled in a temporary test runner; the full database suite was not verified against PostgreSQL.
