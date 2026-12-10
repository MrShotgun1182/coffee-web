# Tasks

## 1. Fulfillment state and audit

- [ ] 1.1 Add sourcing, out-for-delivery, and delivered states and an actor-attributed transition record through an additive migration; verify legacy orders and invoice snapshots remain intact with migration and model checks.
- [ ] 1.2 Implement atomic adjacent advance and one-step correction with a required reason and expected-status validation; verify paid eligibility, rejected skips, repeated requests, and concurrent submissions on PostgreSQL.

## 2. Staff operations

- [ ] 2.1 Add protected advance and correction forms to order details and display the complete internal transition history; verify active staff and administrators can act, customers cannot, and invalid forms leave state unchanged.
- [ ] 2.2 Extend order-list status filtering for all fulfillment states while preserving search, payment, and delivery-date filters; verify combinations and ordering in back-office tests.

## 3. Customer status

- [ ] 3.1 Show the current Persian fulfillment label on the owner-scoped dashboard and order detail without stage times, correction reason, or audit history; verify changes and corrections appear correctly and cross-account access remains denied.
- [ ] 3.2 Verify the receipt-approval and coordination paths still release paid orders to ready for sourcing, then exercise the complete fulfillment path and correction with application checks and responsive mobile, tablet, and desktop views.
