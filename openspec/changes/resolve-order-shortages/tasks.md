# Tasks

## 1. Shortage and resolution records

- [x] 1.1 Add additive models for unavailable quantities, customer-approved final goods and substitute snapshots, telephone decision, cancellation, and manual return confirmations; verify migrations preserve older orders, immutable order items, and invoices.
- [x] 1.2 Implement transactional resolution actions for partial fulfillment, equal-priced or cheaper substitutes, and full cancellation at any fulfillment stage; verify totals from original snapshots, required phone agreement, late shortages, invalid substitutes, revision conflicts, and repeat submissions on PostgreSQL.

## 2. Manual returns and support workflow

- [x] 2.1 Calculate outstanding return from paid total and latest agreed final goods and implement staff confirmation of actual off-site transfers; verify partial returns, full cancellation, excess prevention, repeat submissions, subsequent amended outcomes, and simultaneous operators.
- [x] 2.2 Add staff order-detail controls for shortage quantities, customer choice, substitutes, cancellation and simple transfer confirmation, with a readable audit of prior agreements; verify active staff and administrators can act and customers cannot.

## 3. Customer presentation and integration

- [x] 3.1 Show the owner their latest agreed final goods, cancellation or current status, original paid total, and confirmed returned amount; verify original invoice remains unchanged, internal notes remain private, and other customers are denied access.
- [x] 3.2 Exercise the paid receipt-to-shortage flow, partial order, approved substitution, full cancellation, and post-delivery report with application checks; verify the affected staff and customer pages at mobile, tablet, and desktop widths.
