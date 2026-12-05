# Tasks

## 1. Category model and hierarchy

- [x] 1.1 Add the catalog app, category model, and initial migration. Verify on PostgreSQL that root and child categories persist with UUIDs and the expected fields.
- [x] 1.2 Implement hierarchy validation for creation and reparenting, including a database constraint against self-parenting and transactional serialization of hierarchy changes. Test valid moves, third-level attempts, cycles, and concurrent conflicting edits.

## 2. Read rules

- [x] 2.1 Expose effective visibility and sibling ordering through the catalog repository. Test parent deactivation and reactivation, inactive children, and stable ordering within a sibling group.
- [x] 2.2 Expose leaf eligibility independently of active state. Test childless roots, roots with active or inactive children, and child categories.

## 3. Admin and verification

- [x] 3.1 Wire category creation, editing, ordering, activation, and deactivation into Django Admin. Test admin authorization and verify invalid hierarchy submissions surface field or form errors without saving.
- [x] 3.2 Run Django checks, migration verification, and the accounts and catalog test suites against PostgreSQL in Docker. Verify no migrations are missing and the existing accounts schema still works.
