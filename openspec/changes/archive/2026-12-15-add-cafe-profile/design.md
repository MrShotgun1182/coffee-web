# Design

## Context

See proposal.md and specs/cafe-profile/spec.md. Registration currently creates a customer and redirects to login. Successful login goes to a safe `next` URL or the profile. The profile stores a personal name and shows order history. Back-office order detail already loads the order's customer and is protected by the active-staff guard. There is no café profile model yet, and the repository has no production customers.

## Goals / Non-Goals

**Goals:** Capture optional café contacts without delaying registration or checkout, persist a one-time enrichment invitation across sessions, and make the completeness indicator deterministic from saved fields.

**Non-Goals:** Café verification, staff approval, saved delivery addresses, customer identity changes, or extra permissions based on completeness.

## Decisions

1. Add an optional one-to-one café profile associated with the existing user, containing café name, landline, mobile, and a durable invitation-shown marker. Create the record lazily or with a safe default for customers who have none. Keep the existing login mobile separate from the café mobile; editing either café phone must not change authentication details. Additive migration leaves existing development records usable.
2. After the first successful login for a newly registered incomplete customer, show a one-time invitation on the profile page, including a skip action. Track that it was shown so returning logins do not repeat it, even when skipped. Preserve safe `next` redirect behavior: when login leads directly to checkout or another page, show the invitation at the next profile visit without interrupting the destination. Keep the editable café fields available on the account tab indefinitely.
3. Use explicit landline and mobile fields with separate Iranian-number validation; normalize acceptable digit forms and spacing before saving. Permit either number or both, and permit empty values because enrichment is optional. Validate submitted nonempty numbers before replacing any existing fields. Derive completeness from nonblank trimmed personal name and café name plus at least one valid saved café phone, rather than storing a second status flag that can become stale.
4. Reuse the existing active-staff guard and loaded customer on back-office order detail to display café data. Show absent details plainly. Keep the customer account view owner scoped. A completeness indicator is distinct from any future verification status and never gates orders.

## Risks / Trade-offs

- A customer may leave the account page before filling the one-time invitation. The account tab continues to offer editable fields and shows incomplete status.
- Café phone formats vary. The form must accept supported Iranian landline and mobile formats while preserving a clear validation error for malformed nonempty values.
- A later change to personal name or café data alters completeness. Deriving it on each view keeps the displayed result current.

## Migration Plan

1. Add the one-to-one profile table without rewriting user or order records. Accounts with no profile display incomplete information and continue to place orders.
2. Deploy the account and staff views with the migration. Verify normal registration, safe login redirect, invitation skip and later edits.
