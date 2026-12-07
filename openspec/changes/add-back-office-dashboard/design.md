# Design

## Context

The project uses Django templates, mobile-number authentication, and a Compose startup that runs migrations before local seeding. The order model stores registration timestamps, snapshot totals in toman, and payment status. The current payment workflow only records pending payments.

## Goals / Non-Goals

**Goals**

- Deliver the approved light back-office shell and a read-only summary based on persisted orders.
- Provision a local-only staff account through Compose using the existing user fields and login.

**Non-Goals**

- Management pages for the six future sidebar sections.
- Payment processing, receipt review, analytics exports, or authentication schema changes.

## Decisions

- Use [the selected shell](references/selected-dashboard-shell.png) for the cream right sidebar, staff identity header, and typography. Add summary cards, two charts, and the table to its main area. Stack the charts on narrow displays and constrain table overflow to its own region.
- Add a dedicated Django route and template. Use the existing login flow and check active staff authorization server-side before querying order data. Keep the existing Django admin URL available.
- Compute local day intervals in Asia/Tehran and use timezone-aware database aggregation. Read counts and totals from the order model and fetch the five newest orders with related customer names. Display a neutral placeholder when a customer name is blank. Keep status text and numbers readable without relying on color.
- Add a development management command invoked by Compose after migrations. Use opt-in runtime environment settings with a sample mobile such as `09120000000` and display name `staff`. Keep actual passwords in the local `.env`. Use the normalized unique mobile for repeatable provisioning and preserve any existing account at that number.

## Risks / Trade-offs

- Registered order value includes pending amounts. Keep the label explicit until payment reconciliation introduces collected revenue data.
- The sample mobile can collide with existing development data. Preserve existing privileges and identify the collision so an unused mobile can be configured.
