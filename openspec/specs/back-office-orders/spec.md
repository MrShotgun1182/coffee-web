# back-office-orders Specification

## Purpose

Give active staff access to all orders, receipt review, and delivery coordination so paid orders enter sourcing with a usable delivery window.

## Requirements

### Requirement: Staff can find and inspect all orders

The Persian right-to-left back office SHALL let active staff view all orders, including orders without receipts. Staff SHALL be able to search by order number or customer mobile and filter by payment status and delivery date. The order detail SHALL show customer contact, saved item and price details, address, original and current delivery windows, payment and invoice state, and receipt history.

#### Scenario: Staff combine order filters
- **WHEN** staff search by order number or mobile and apply payment and delivery-date filters
- **THEN** the list shows matching orders, including unpaid and expired orders when they match
- **AND** the delivery-date filter uses the current scheduled delivery date

#### Scenario: Staff inspect an order after a schedule change
- **WHEN** staff open an order with a rescheduled window
- **THEN** the original and updated windows, coordination note, actor and timestamp are visible
- **AND** the original items, quantities and amounts remain available

### Requirement: Staff can open payment review and delivery queues

The back office SHALL provide a Payments and Receipts queue for receipts awaiting review and order views for paid orders ready for sourcing and paid orders awaiting delivery coordination. Active staff SHALL be able to open the corresponding order from each queue.

#### Scenario: A receipt stays pending overnight
- **WHEN** staff filter the queue after the receipt deadline
- **THEN** timely receipts still awaiting a decision remain available for review
- **AND** unpaid or under-review orders do not appear in the sourcing queue

### Requirement: Approval checks the original delivery window

The system SHALL compare the recorded approval time with the original delivery date and window start in Asia/Tehran. Approval strictly before the start SHALL make the paid order ready for sourcing in its original window. Approval at or after the start SHALL mark the paid order as needing delivery coordination and hold it out of sourcing.

#### Scenario: Approval happens before the original start
- **WHEN** staff approve a receipt at 07:30 for an original 08:00 to 10:00 window that day
- **THEN** the paid order becomes ready for sourcing with the original window

#### Scenario: Approval happens at or after the original start
- **WHEN** staff approve a receipt at 08:00, at 08:30, or after the 08:00 to 10:00 window has ended
- **THEN** payment is approved and the invoice is issued
- **AND** the paid order appears in the delivery coordination queue and stays out of sourcing

### Requirement: Staff can coordinate a future delivery window

For a paid order awaiting coordination, active staff SHALL log the outcome of coordination with the customer and choose a future active window on a service date. The system SHALL record the new window, actor and time, preserve the original window, display the new schedule to the customer, and release the order to sourcing.

#### Scenario: Staff save the agreed window
- **WHEN** staff save a coordination note and an eligible future delivery window
- **THEN** the order becomes ready for sourcing with the new window
- **AND** the payment, invoice and original window snapshot are preserved

#### Scenario: The proposed window is no longer available
- **WHEN** the proposed start is at or before the current time, the window has changed or become inactive, the date is closed, or the coordination note is blank
- **THEN** the system rejects the update without releasing the order and shows current options

### Requirement: Require staff access for order operations

Staff order pages, receipt review queues, approval, rejection and rescheduling SHALL use the existing server-side active-staff authorization. Staff mutations SHALL require protected form submissions.

#### Scenario: A customer requests a staff route
- **WHEN** an authenticated customer attempts to use a staff view or action
- **THEN** the system denies access without exposing staff data or changing the order
