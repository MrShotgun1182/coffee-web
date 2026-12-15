# Proposal

## Why

Support staff need a dedicated Persian workspace where they can see order activity and recent orders at a glance. A shared sidebar gives future support workflows a place to live.

## What Changes

- Add a staff-only dashboard at `/back-office/` based on the selected light-sidebar design.
- Show three order summaries, two seven-day charts, and a read-only table of the five most recently registered orders.
- Show future modules in the sidebar with a coming-soon label. Keep `/admin/` available for existing management workflows.
- Provision an optional development staff account on Docker Compose startup after migrations, using the existing mobile-based account model.

## Capabilities

### New Capabilities

- `back-office-dashboard` covers staff access, navigation, order summaries, charts, and recent orders.
- `development-staff-account` covers local Docker account provisioning.

### Modified Capabilities

## Impact

Django URL routing, templates, CSS, order queries, the existing login flow, and development Compose startup.
