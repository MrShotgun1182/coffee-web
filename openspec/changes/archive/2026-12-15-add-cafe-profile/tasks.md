# Tasks

## 1. Café data and form

- [x] 1.1 Add an optional one-to-one café profile and invitation marker through an additive migration; verify customers with no profile still register, log in, and order.
- [x] 1.2 Add editable café name, separate landline and mobile fields with Iranian-number validation and normalization; verify either or both can be saved, invalid nonempty inputs preserve earlier values, and login mobile does not change.

## 2. Customer account flow

- [x] 2.1 Show a one-time café-completion invitation after a new customer's sign-in, with a skip option and safe preservation of login `next` redirects; verify subsequent sign-ins do not repeat it and account editing remains available.
- [x] 2.2 Show complete/incomplete status from personal name, café name, and at least one café number on the account page; verify updates and clearing fields change status and incomplete accounts can still check out.

## 3. Staff access and integration

- [x] 3.1 Show saved café name and both numbers in active staff and administrator order details; verify customer account privacy and unchanged access control.
- [x] 3.2 Exercise register, first sign-in, invitation skip, later profile editing, order placement, and staff order inspection; verify the affected pages at mobile, tablet, and desktop widths and run relevant application checks.
