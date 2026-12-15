# bank-transfer-receipts Specification

## Purpose

Let customers pay the full amount of a saved order by bank transfer and let staff verify the receipt, record a decision, and issue an invoice.

## Requirements

### Requirement: Provide stable bank transfer instructions

A Django administrator SHALL configure one active bank destination with a bank name, account holder and one card or IBAN number. The customer's order page SHALL display the recorded destination, the full saved amount in toman and the Tehran receipt deadline. The order SHALL retain the destination shown to its customer.

#### Scenario: An administrator changes the destination
- **WHEN** an administrator replaces the active destination after a customer receives instructions
- **THEN** the existing order retains those instructions and subsequent new orders use the replacement

#### Scenario: Payment instructions are unavailable
- **WHEN** a customer attempts a new receipt-based checkout while there is no configured destination
- **THEN** checkout explains that payment is unavailable and preserves the cart

### Requirement: Enforce the receipt submission deadline

Only the order owner SHALL submit a receipt before 20:00 Asia/Tehran on the day before the original delivery date. The system SHALL use server time and allow one receipt under review per unpaid order. The order page SHALL show review status, rejection feedback, and an expired submission state when applicable.

#### Scenario: Submit before the deadline
- **WHEN** the owner submits a valid image before the deadline and there is no receipt under review or approved payment
- **THEN** the system records the receipt and submission time, displays the under-review state and keeps the order ineligible for sourcing

#### Scenario: Submit at or after 20:00
- **WHEN** the owner submits at or after the order's deadline
- **THEN** the system refuses the upload
- **AND** if the order has no receipt under review or approved payment, the order page indicates that submissions have closed

#### Scenario: A timely receipt awaits a decision after the deadline
- **WHEN** the deadline passes with a receipt under review
- **THEN** the receipt remains in the staff queue and the customer's order page continues to show it under review

#### Scenario: Submit while another receipt is under review
- **WHEN** a customer tries to upload another receipt while one is under review, including simultaneous submissions
- **THEN** at most one receipt is accepted for review and its image remains unchanged

#### Scenario: Replace a rejected receipt before the deadline
- **WHEN** the owner submits a valid replacement before the original deadline after a rejection
- **THEN** the new receipt enters review and staff retain access to the prior attempt and decision

#### Scenario: The receipt is rejected after the deadline
- **WHEN** staff reject an on-time receipt at or after the deadline
- **THEN** the customer sees the rejection reason and a support contact
- **AND** the submission window stays closed

### Requirement: Validate and authorize receipt images

The system SHALL accept decoded JPEG, PNG and WebP files up to 5 MB. Only the order owner and authenticated active staff SHALL be able to retrieve a receipt image through an authorized route. Receipt files SHALL be kept outside public media access.

#### Scenario: The file is invalid or too large
- **WHEN** a submitted file cannot be decoded as a supported format or exceeds the size limit
- **THEN** the system explains the error, creates no attempt and allows retry before the deadline

#### Scenario: A different customer requests a receipt
- **WHEN** a customer requests an image belonging to another customer's order
- **THEN** the system returns a not-found response without disclosing receipt or order data

### Requirement: Staff decide receipts manually

Active staff SHALL verify the receipt image for one transfer of the full order amount to the saved destination. Staff SHALL handle discrepancies and possible receipt reuse through manual review. Approval SHALL be available after the receipt deadline. Every decision SHALL record the reviewer and timestamp. Rejection SHALL require a customer-visible reason.

#### Scenario: Staff approve a verified transfer without a reference
- **WHEN** staff confirm that the receipt covers the full amount and approve it without entering a tracking number
- **THEN** the system records a verified payment and the staff decision

#### Scenario: Staff reject a receipt
- **WHEN** staff reject the receipt with a reason
- **THEN** the system stores the reason and decision history and leaves the order unpaid
- **AND** staff can direct amount discrepancies or unresolved cases to support

#### Scenario: Two staff members decide the same receipt
- **WHEN** concurrent or retried requests attempt to decide the same receipt
- **THEN** only the first committed decision takes effect
- **AND** a later request sees the recorded result without changing it or creating another payment or invoice

### Requirement: Issue one private invoice on approval

Receipt approval SHALL atomically record the paid state and issue one invoice with a unique number, issue timestamp, saved line details and amounts, order total in toman and paid state. The customer's private order page SHALL show the invoice once issued. Later catalog and delivery changes SHALL leave the invoice amounts and line details unchanged.

#### Scenario: Staff approve an on-time receipt after the deadline
- **WHEN** staff verify and approve a receipt that was submitted before the deadline
- **THEN** the customer can see the invoice and paid state even if the order is waiting for delivery coordination

#### Scenario: Invoice persistence fails
- **WHEN** a failure prevents an invoice from being saved during approval
- **THEN** the receipt remains under review and no paid state or sourcing release is committed
