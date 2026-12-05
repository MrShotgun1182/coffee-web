# Tasks

## 1. Account model and migrations

- [ ] 1.1 Add the accounts app, custom user model and manager, initial migration, and `AUTH_USER_MODEL`. Verify that a fresh PostgreSQL database migrates successfully in Docker and that account IDs are UUIDs.
- [ ] 1.2 Implement and test normalization of local and international Iranian mobile numbers and Persian digits. Verify invalid numbers fail and the database enforces uniqueness across equivalent submissions.
- [ ] 1.3 Document the database transition and rollback in the README. Verify the instructions distinguish fresh volumes from databases with existing auth migrations and preserve existing data by default.

## 2. Registration, sessions, and profile

- [ ] 2.1 Add public customer registration with Django password validation and hashing. Test invalid input, duplicate numbers, concurrent equivalent submissions, and attempted privilege escalation.
- [ ] 2.2 Add session login and POST logout with CSRF protection. Test equivalent mobile forms, generic failures for unknown or inactive accounts and bad passwords, and that logout closes access to the profile.
- [ ] 2.3 Add authenticated profile display and name updates. Test anonymous access, cross-account submissions, and attempted edits to mobile and privileges.

## 3. Admin and Docker verification

- [ ] 3.1 Wire the custom user into Django Admin and document trusted first-admin provisioning. Verify an active provisioned admin can enter and customers and inactive admins are denied.
- [ ] 3.2 Render accounts pages with app-local Django templates extending the Tailwind base. Verify the forms, errors, and stylesheet load after rebuilding the Docker image.
- [ ] 3.3 Run Django checks and the accounts tests against PostgreSQL in Docker. Verify no migrations are missing and exercise registration, login, name update, logout, and admin access end to end.
