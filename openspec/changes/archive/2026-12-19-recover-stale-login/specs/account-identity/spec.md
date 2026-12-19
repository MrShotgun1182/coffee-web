## ADDED Requirements

### Requirement: Stale login recovery
The system SHALL reject stale login POSTs without authenticating the supplied credentials and provide a safe retry.

#### Scenario: Anonymous staff login
- **WHEN** the CSRF cookie changes before submission
- **THEN** a fresh unbound login form retains a safe local destination

#### Scenario: Login completed in another tab
- **WHEN** an authenticated browser submits an obsolete login token
- **THEN** it receives a continuation link without switching accounts or granting permissions
