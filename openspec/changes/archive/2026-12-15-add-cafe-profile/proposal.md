# Proposal

## Why

Customer accounts currently keep only a personal name and login mobile. The team needs optional café contact details for order follow-up, and customers need a clear indication of whether their account information is complete.

## What Changes

- Let customers save and edit a café name, a café landline, and a café mobile as separate fields. Either café phone can be provided independently, and both can be kept.
- After a new customer registers and signs in, show a one-time opportunity to complete the café information with a skip option; keep the form available in the account page thereafter.
- Show "complete" when the customer's personal name and café name are present along with at least one café phone, and "incomplete" otherwise. Completing the profile does not gate checkout.
- Show saved café contact details to active staff and administrators when inspecting the customer's order. Keep the customer's profile private from other customers.

## Capabilities

### New Capabilities

- `cafe-profile`: Optional café contact data, one-time completion invitation, account completeness indicator, and authorized staff visibility.

### Modified Capabilities

None. The repository has no published baseline specs. Earlier account and dashboard change specifications describe the existing identity and profile behavior.

## Impact

Account model and migration, login and account flows, customer profile UI, and back-office order details. Café approval and verification are future decisions; completion only reflects the presence of contact details. Delivery address remains specific to each order.
