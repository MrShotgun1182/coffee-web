# Design

## Context

The Docker Compose scaffold runs Django 5.2 against PostgreSQL. Django's default auth migrations already ran on the development database. The repository has an empty `apps/` directory, uses app-local template discovery, and compiles Tailwind within the image build.

## Goals / Non-Goals

**Goals**

- Establish a swappable UUID account model, canonical Iranian mobile identity, session flows, and separate customer and admin authorization.
- Verify the design using PostgreSQL in Docker and follow the project's Django layer boundaries.

**Non-Goals**

- Password recovery, SMS verification, self-service mobile changes, café profiles, and order history.

## Decisions

1. **Use a custom user in the initial accounts migration.** Define `accounts.UserModel` with a UUID primary key, unique mobile number, name, timestamps, and Django auth and permission fields. Set `AUTH_USER_MODEL` to `accounts.UserModel` and use the mobile number as `USERNAME_FIELD`. This replaces the scaffold's default integer identity. Future model relations reference the swappable user setting.
2. **Normalize mobile numbers consistently.** Convert Persian digits to ASCII and map local `09XXXXXXXXX` and international `+989XXXXXXXXX` inputs to `+989XXXXXXXXX`. Validate that canonical shape and enforce uniqueness in PostgreSQL. Reuse normalization at registration, login, and trusted provisioning. Handle uniqueness collisions at save time so simultaneous registrations cannot create duplicate accounts.
3. **Reuse Django authentication.** Use Django password validation and hashing, session middleware, and CSRF-protected forms. Use the submitted password only for hashing or authentication. Require POST for logout. Use a generic login failure for unknown identifiers, incorrect passwords, and inactive accounts.
4. **Restrict privileged access at the server.** Public registration creates accounts with no staff, superuser, or administrator permissions. Provision the initial administrator through Django's trusted management flow and use Django's active, staff, and permission checks for access. Use self-service forms that accept only the name and derive the owner from the authenticated session.
5. **Follow the project's application layers.** Use function-based typed views with forms at the HTTP boundary, actions for use-case coordination, services for domain rules, and repositories for application-owned database access. Use package aliases and public exports. Django-managed auth and admin integrations use the architecture guide's framework exceptions. Render Tailwind-styled app templates that extend the shared base template.

## Risks / Trade-offs

- A number may be mistyped or claimed without verification → Validate its format, keep verification outside this change, and avoid presenting the number as verified.
- Database state from the scaffold may use the default user model → Verify migration history before switching an existing database and use the migration plan below.
- Equivalent input forms or concurrent sign-ups may collide → Use one canonical representation and a database uniqueness constraint, then convert the expected collision into a validation error.

## Migration Plan

1. Add the custom user in the first accounts migration. Verify the complete migration chain on a fresh, isolated PostgreSQL volume and confirm admin provisioning there.
2. Inventory existing databases and check for accounts or other data that must be retained. Preserve every existing volume by default. For disposable development data, use a fresh volume or obtain explicit approval before a reset. If data must be retained, prepare, review, and rehearse a separate transition before switching that database.
3. Keep the prior app version and database backup or volume paired for rollback. Avoid starting either app version against an incompatible migration history.
