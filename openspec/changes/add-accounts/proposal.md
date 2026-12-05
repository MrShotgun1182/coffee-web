# Proposal

## Why

Coffee Web needs a stable account identity before orders, payments, and audit history can reference users. Implement the account foundation for ACC-01 and the identity portion of ACC-02 in the SRS.

## What Changes

- Add customer registration, session login with Iranian mobile number and password, logout, and self-service name editing.
- Introduce UUID-based accounts with one canonical mobile number per account and distinct customer and administrator access.
- Keep café profile details, order history, password recovery, SMS verification, and self-service mobile changes outside this change.
- **BREAKING** Replace the scaffold's default Django user model. Databases that already ran the default auth migrations need an explicit migration or development database transition.

## Capabilities

### New Capabilities

- `account-identity`: Customer credentials, session flows, profile name changes, and administrator access boundaries.

### Modified Capabilities

None.

## Impact

Affects the Django accounts app, authentication settings, admin, templates, and PostgreSQL migration history. Future apps can reference accounts through Django's swappable user model.
