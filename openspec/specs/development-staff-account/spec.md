# development-staff-account Specification

## Purpose

Offer a reproducible local Docker sign-in account for checking the back-office dashboard during development.

## Requirements

### Requirement: Seed an optional local development staff account

Development Docker Compose startup SHALL support opt-in staff seeding after database migrations. It SHALL read the mobile, display name, and password from the local environment, normalize the mobile through existing account rules, and create an active staff account without superuser privileges. Credentials SHALL be supplied at container runtime and the password SHALL be stored using Django's password hashing.

#### Scenario: Development seeding is enabled with a valid new mobile

- **WHEN** the development web service starts after migrations with valid seeding settings and an unused mobile number
- **THEN** the application creates an active staff account that can sign in through the existing mobile login

#### Scenario: The configured account already exists

- **WHEN** development startup encounters an existing account with the configured mobile
- **THEN** it leaves the existing password, name, activation status, and permissions intact without creating a duplicate

#### Scenario: Development seeding is disabled

- **WHEN** the development opt-in setting is unset or disabled
- **THEN** startup proceeds without provisioning an account
