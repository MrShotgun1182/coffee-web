# account-identity Specification

## Purpose

Provide a stable identity for customers and administrators, with separate access boundaries and a customer-facing session flow.

## Requirements

### Requirement: Customer registration and identity

The system SHALL allow public registration with an Iranian mobile number and password. Each account SHALL have a stable UUID, an active state, and a unique canonical mobile number. Public registration SHALL create a customer account only.

#### Scenario: Register with a local mobile number

- **WHEN** a visitor registers with an unused valid Iranian mobile number in local format and a valid password
- **THEN** the system creates a customer account with a UUID and stores the number in canonical `+989XXXXXXXXX` form

#### Scenario: Equivalent forms share one identity

- **WHEN** a visitor attempts registration with a number already registered in another accepted form, including Persian digits or the international form
- **THEN** the system rejects the request without creating a second account

#### Scenario: Invalid registration input

- **WHEN** a visitor supplies an invalid mobile number or a password that fails validation
- **THEN** the system rejects registration and does not create an account

#### Scenario: Public registration requests elevated privileges

- **WHEN** a public registration submission contains administrator or staff fields
- **THEN** the submission does not grant administrator or staff access

### Requirement: Customer sessions

The system SHALL support customer login with the registered mobile number and password and SHALL allow an authenticated customer to end their session.

#### Scenario: Login with an equivalent mobile format

- **WHEN** an active customer submits a correct password and any accepted representation of their registered mobile number
- **THEN** the system authenticates the customer and starts a session

#### Scenario: Authentication fails

- **WHEN** the number is invalid or unknown, the password is incorrect, or the account is inactive
- **THEN** the system does not create a session and shows an authentication failure without revealing account existence

#### Scenario: Logout

- **WHEN** an authenticated customer submits a valid logout request
- **THEN** the system ends the session and subsequent profile requests require login

### Requirement: Customer name editing

The system SHALL allow authenticated customers to view their own name and mobile number and update their own name. The mobile number and account privileges SHALL be read-only in the customer profile.

#### Scenario: Update own name

- **WHEN** an authenticated customer submits a valid name change
- **THEN** the system updates only that customer's name

#### Scenario: Attempt to change protected fields

- **WHEN** a customer submits another account identifier, a new mobile number, or privileged fields to the profile endpoint
- **THEN** the system does not modify another account or any protected field

#### Scenario: Anonymous profile request

- **WHEN** a visitor without a session opens or submits the customer profile
- **THEN** the system requires authentication and does not disclose or modify account data

### Requirement: Administrator access

The system SHALL grant access to the MVP administration interface only to active accounts provisioned through a trusted administrative process with administrator privileges.

#### Scenario: Provisioned administrator signs in

- **WHEN** an active, authorized administrator submits valid credentials to the administration interface
- **THEN** the administrator can access the MVP administrative interface

#### Scenario: Customer attempts to use the administration interface

- **WHEN** a customer attempts to access the administration interface
- **THEN** the system denies access to administrative functions

### Requirement: Stale login recovery
The system SHALL reject stale login POSTs without authenticating the supplied credentials and provide a safe retry.

#### Scenario: Anonymous staff login
- **WHEN** the CSRF cookie changes before submission
- **THEN** a fresh unbound login form retains a safe local destination

#### Scenario: Login completed in another tab
- **WHEN** an authenticated browser submits an obsolete login token
- **THEN** it receives a continuation link without switching accounts or granting permissions
