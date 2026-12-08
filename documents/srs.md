# Product Requirements and Data Specification — Next-Day Café Supply Platform

**Version:** 1.0 — Review draft  
**Audience:** Engineering and QA teams  
**Delivery:** Responsive customer website and web admin panel  
**Initial coverage:** One selected district of Tehran, Iran

## 1. Purpose, scope, and exclusions
The service allows any registered customer—not only verified café managers—to browse categorized products, place an order for next-morning delivery, pay, receive an invoice, and track order status. The internal team sources products and delivers them. The MVP includes a responsive web experience, not separate native apps.

This document specifies **functional requirements, business rules, logical database fields, exception scenarios, and acceptance criteria**. It deliberately does **not** prescribe software architecture, frontend/backend layering, folder conventions, implementation patterns, detailed API contracts, or visual UI components. The team's separate architecture specification governs those matters. Database types below are logical recommendations rather than a database-engine selection.

## 2. Roles and account policy
**Customer:** Simple registration and login; browse products; maintain optional café details; manage cart; provide free-text address; select two-hour delivery window; pay by gateway or bank transfer receipt; view invoices and order history; contact support for cancellations.

**Admin:** One full-access role in the MVP; manage categories, products, pricing, availability, order statuses, manual payment verification, notes, cancellations, and refunds. No distinct sourcing or courier roles in the MVP.

Anyone can register and order without identifying a café. Optional café name and phone may be collected later; account verification and related benefits are future features and do not gate ordering in the MVP.

## 3. Functional requirements
| ID | Capability | Requirement |
|---|---|---|
| ACC-01 | Registration/login | Minimal account creation and suitable authentication; a contact number is required for order coordination. |
| ACC-02 | Profile | Customer name, phone, optional café name/phone, and order history. |
| CAT-01 | Catalog | Categories, active product listing, details, current selling price. |
| CAT-02 | Product administration | Create/edit/deactivate products; manage images, unit, order quantity constraints, selling price, and orderability. |
| CART-01 | Cart | Add/remove/change quantities, calculate totals, enforce configurable minimum order amount. |
| ORD-01 | Checkout | Free-text delivery address, eligible delivery date and two-hour slot; snapshot item details and prices. |
| ORD-02 | Cutoff | Orders for next-morning delivery must meet the 20:00 Tehran-time cutoff. |
| ORD-03 | Delivery windows | Customer chooses among admin-configured two-hour slots; no slot capacity limits in MVP. |
| ORD-04 | Tracking | Customer sees order status and history. |
| PAY-01 | Gateway | Online payment with verified outcome; failed/unverified payments cannot enter sourcing. |
| PAY-02 | Bank transfer | Display bank account information and allow receipt-image upload. |
| PAY-03 | Manual approval | Admin verifies a timely transfer receipt and accepts or rejects it. A paid order needs an eligible delivery window before it enters sourcing. |
| INV-01 | Invoice | Unique invoice number, immutable line-item price snapshots, quantities, total, timestamps, payment state. |
| OPS-01 | Fulfillment | Admin sees eligible orders and advances registered → sourcing → out for delivery → delivered. |
| OPS-02 | Shortages | Resolve by telephone, log note, manually adjust/cancel and record financial consequence. |
| OPS-03 | Cancellation | No self-service cancellation; display support contact; admin handles cancellation. |
| OPS-04 | Service area | Accept free-text address, show coverage warning, verify service area manually. |
| FIN-01 | Refund | Manual off-platform refund with amount, reason, reference, date, and operator recorded. |
| DATA-01 | Event history | Preserve order, payment verification, status change, and delivery timestamps for later BI. |

## 4. Business rules
1. **Time zone and cutoff:** All operational cutoff checks use `Asia/Tehran`. For bank transfer, new orders and receipt uploads close at 20:00 on the day before delivery. Timely receipts remain reviewable. Approval before the original window starts releases the paid order. At or after that start, staff confirm a future window with the customer before release.
2. **Delivery windows:** Two hours each; available start/end times are configurable. Unlimited selection capacity in MVP, with manual dispatch planning.
3. **Pricing:** Admin may manually change catalog prices at any time; no automatic/live dynamic pricing. Revalidate cart price at checkout; once the order/invoice is finalized, snapshot unit prices and totals. Later catalog edits never change earlier invoices.
4. **Payment:** Gateway and bank-transfer receipt are supported. Payment state is separate from fulfillment state. Receipt upload alone does not prove payment. Financial operations must be idempotent.
5. **Fulfillment states:** `registered`, `sourcing`, `out_for_delivery`, `delivered`; `cancelled` is an exceptional admin-only terminal state. Pending receipt approval is a separate payment state, not a fulfillment state.
6. **Minimum order:** Admin-configurable monetary threshold; initial amount TBD. Tiered shipping fees, coupons, and advanced financial analytics are out of scope.
7. **Shortage/refund:** Resolve by phone and admin action. Record actual fulfilled quantity and any manual refund; do not silently overwrite original invoiced values. Credit-note/accounting procedure remains to be determined.
8. **Geographic coverage:** Configurable service-area warning; no automated geofencing in MVP.

## 5. Logical data dictionary
Types: `UUID`, `VARCHAR(n)`, `TEXT`, `DECIMAL(18,2)`, `DECIMAL(18,3)`, `INTEGER`, `BOOLEAN`, `DATE`, `TIME`, `TIMESTAMP_TZ`, `ENUM`. `*` denotes required. Unless stated otherwise, tables have `id* UUID` as primary key and `created_at*`, `updated_at* TIMESTAMP_TZ`. Monetary currency must be consistent (IRR vs toman: open decision).

### User
`id* UUID`; `full_name VARCHAR(150)`; `phone* VARCHAR(20) UNIQUE`; `auth_identity* VARCHAR(255)` (identifier for selected authentication method); `role* ENUM(customer,admin)`; `is_active* BOOLEAN`; `created_at*`; `updated_at*`.

### CafeProfile
`id* UUID`; `user_id* UUID FK User UNIQUE`; `cafe_name VARCHAR(200)`; `cafe_phone VARCHAR(20)`; `verification_status* ENUM(unverified,pending,verified)` (future-facing, not required for purchase); `created_at*`; `updated_at*`.

### Category
`id* UUID`; `name* VARCHAR(150)`; `parent_id UUID FK Category`; `sort_order* INTEGER`; `is_active* BOOLEAN`; `created_at*`; `updated_at*`.

### Product
`id* UUID`; `sku* VARCHAR(80) UNIQUE`; `name* VARCHAR(255)`; `category_id* UUID FK Category`; `description TEXT`; `brand VARCHAR(150)`; `unit* ENUM(piece,pack,kg,liter,other)`; `unit_quantity* DECIMAL(18,3)` (e.g., 1 liter or pack of 12); `min_order_quantity* DECIMAL(18,3)`; `quantity_step* DECIMAL(18,3)`; `sale_price* DECIMAL(18,2)`; `is_active* BOOLEAN`; `is_orderable* BOOLEAN` (sourceable, distinct from on-hand stock); `created_at*`; `updated_at*`. Constraints: nonnegative price; positive unit size/minimum/step.

### ProductImage
`id* UUID`; `product_id* UUID FK Product`; `storage_key* VARCHAR(500)`; `alt_text VARCHAR(255)`; `sort_order* INTEGER`; `is_primary* BOOLEAN`; `created_at*`; `updated_at*`. Maximum one primary image per product.

### DeliverySlot
`id* UUID`; `label* VARCHAR(80)`; `start_time* TIME`; `end_time* TIME`; `is_active* BOOLEAN`; `sort_order* INTEGER`; `created_at*`; `updated_at*`. Exactly two hours long; no enforced capacity.

### Order
`id* UUID`; `order_number* VARCHAR(50) UNIQUE`; `user_id* UUID FK User`; `delivery_address* TEXT`; `delivery_date* DATE`; `delivery_slot_id* UUID FK DeliverySlot`; `delivery_window_start* TIME`; `delivery_window_end* TIME` (slot snapshot); `status* ENUM(registered,sourcing,out_for_delivery,delivered,cancelled)`; `payment_status* ENUM(pending,under_review,paid,rejected,failed,refunded,partially_refunded)`; `subtotal* DECIMAL(18,2)`; `total* DECIMAL(18,2)`; `placed_at TIMESTAMP_TZ`; `payment_confirmed_at TIMESTAMP_TZ`; `delivered_at TIMESTAMP_TZ`; `cancelled_at TIMESTAMP_TZ`; `cancellation_reason TEXT`; `created_at*`; `updated_at*`. Unpaid checkout attempts may be represented as a separate draft/checkout record or a preliminary order state (implementation decision open); they must not appear in the sourcing queue.

### OrderItem
`id* UUID`; `order_id* UUID FK Order`; `product_id* UUID FK Product`; `product_name_snapshot* VARCHAR(255)`; `sku_snapshot* VARCHAR(80)`; `unit_snapshot* VARCHAR(30)`; `unit_quantity_snapshot* DECIMAL(18,3)`; `ordered_quantity* DECIMAL(18,3)`; `unit_price_snapshot* DECIMAL(18,2)`; `line_total* DECIMAL(18,2)`; `fulfilled_quantity DECIMAL(18,3)`; `created_at*`; `updated_at*`. Apply consistent rounding; line total equals ordered quantity × unit price. Preserve shortages separately.

### Payment
`id* UUID`; `order_id* UUID FK Order`; `method* ENUM(gateway,bank_transfer)`; `amount* DECIMAL(18,2)`; `status* ENUM(initiated,pending_review,verified,rejected,failed)`; `gateway_reference VARCHAR(150) UNIQUE NULLABLE`; `bank_transfer_reference VARCHAR(150)`; `receipt_storage_key VARCHAR(500)`; `paid_at TIMESTAMP_TZ`; `verified_at TIMESTAMP_TZ`; `verified_by UUID FK User`; `rejection_reason TEXT`; `created_at*`; `updated_at*`. Multiple attempts per order allowed; no duplicate successful capture/credit.

### Invoice
`id* UUID`; `order_id* UUID FK Order UNIQUE`; `invoice_number* VARCHAR(50) UNIQUE`; `issued_at* TIMESTAMP_TZ`; `total_amount* DECIMAL(18,2)`; `currency* VARCHAR(10)`; `document_storage_key VARCHAR(500)`; `created_at*`; `updated_at*`. Invoice line detail can be reconstructed from immutable OrderItem snapshots; issued invoices are not silently mutated.

### Refund
`id* UUID`; `order_id* UUID FK Order`; `payment_id UUID FK Payment`; `amount* DECIMAL(18,2)`; `reason* TEXT`; `status* ENUM(pending,completed,failed)`; `reference VARCHAR(150)`; `processed_by UUID FK User`; `processed_at TIMESTAMP_TZ`; `created_at*`; `updated_at*`. Total completed refunds cannot exceed confirmed payments.

### OrderStatusHistory
`id* UUID`; `order_id* UUID FK Order`; `from_status VARCHAR(40)`; `to_status* VARCHAR(40)`; `changed_by UUID FK User`; `changed_at* TIMESTAMP_TZ`; `note TEXT`. Append-only history.

### OrderNote
`id* UUID`; `order_id* UUID FK Order`; `author_id* UUID FK User`; `note* TEXT`; `created_at* TIMESTAMP_TZ`; `updated_at* TIMESTAMP_TZ`. Used for telephone resolutions and sourcing issues.

### SystemSetting
`key* VARCHAR(100) PRIMARY KEY`; `value* TEXT`; `updated_by UUID FK User`; `updated_at* TIMESTAMP_TZ`. Initial keys: `minimum_order_amount`, `order_cutoff_time` (default `20:00`), `service_area_notice`, `support_phone`, `bank_account_display`, `currency`.

**Future BI data:** Allow later introduction of a `ProcurementItem` entity containing product, order or consolidated procurement reference, sourced quantity, actual unit cost, timestamp, and supplier. Actual purchase-cost entry and BI dashboards are **not required** in MVP. Sales price snapshots and operational timestamps **are required** from day one.

## 6. Core workflows and exceptions
**Gateway:** Cart → validate pricing, minimum, cutoff, slot → create checkout/payment attempt → gateway payment → server-side verification → mark paid, issue invoice, make order eligible for sourcing. On failure, allow safe retry without duplicate fulfillment or charges.

**Bank transfer:** Cart → show bank details and amount → receipt upload → `under_review` → manual staff review → on approval, record payment and issue the invoice. If the original window has started, coordinate a future one before releasing the order for sourcing. On rejection, accept a replacement before the original deadline and show support contact details after it.

**Shortage/cancellation:** Admin phones customer, logs outcome, records fulfilled quantity and any manual refund; preserve original invoice and auditable adjustments. No customer-side cancellation button.

**Failure scenarios:** Double-clicked checkout, late gateway callbacks, duplicate receipt, price change during checkout, network failure during order submission, invalid upload, and cross-account order access must be handled.

## 7. Nonfunctional and security requirements
- Customers may access only their own records; admin actions require server-side authentication and authorization.
- Validate amounts, quantities, cutoff, and payment status on the server; never trust client-supplied prices.
- Restrict receipt/image file type and size, protect storage and download permissions.
- Audit sensitive actions: price edits, receipt approval, cancellation, and refund (actor + time).
- Ensure idempotent financial processing, consistent state transitions, and transactional critical writes.
- Maintain regular backups and test recovery; encrypt transport and protect secrets.
- Responsive mobile-first usability and acceptable performance on ordinary mobile networks; quantitative targets to be agreed in testing plan.

## 8. Acceptance criteria
- **AC-01:** A customer can order without supplying café details.
- **AC-02:** Next-day orders cannot be finalized after the applicable 20:00 cutoff.
- **AC-03:** Slots last two hours and do not close when many orders select them.
- **AC-04:** Orders below the configured minimum cannot be finalized.
- **AC-05:** Updating catalog price never changes an earlier paid invoice.
- **AC-06:** Receipt upload alone cannot release an order for sourcing; admin approval is required.
- **AC-07:** Failed or unverified payments are never shown as successfully paid.
- **AC-08:** Customers see support contact details instead of online cancellation.
- **AC-09:** Customers cannot access other customers' orders.
- **AC-10:** Admin can record cancellation, notes, status updates, and manual refunds with an audit trail.
- **AC-11:** Free-text address entry works and the service-area notice is shown.

## 9. Out of MVP scope
Native apps; automated geographic validation; courier capacity enforcement, routing, and assignment; online cancellation; multiple admin roles; verified-café privileges or credit accounts; coupons and tiered shipping; advanced BI; automated pricing; automated procurement consolidation; automated bank reconciliation or refunds; detailed visual UI design; software architecture.

## 10. Open decisions before estimation and implementation
1. Actual two-hour slot schedule, earliest/latest delivery time, holidays and no-service days.
2. Minimum order amount and monetary unit (IRR or toman).
3. Authentication method (password or OTP) and minimal identity fields.
4. Gateway payment window and eligibility rules for verification after the checkout cutoff.
5. Credit-note/partial-refund procedure and customer notifications.
6. Bank account and payment gateway provider; service terms and privacy notice.
7. Initial product assortment, unit conventions, quantity and money rounding rules.

**Governance:** Open decisions are not settled requirements. Resolve them before final effort/cost estimation and test planning.
