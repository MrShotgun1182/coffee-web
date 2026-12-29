# Design

## Context

Order lines contain fixed unit and price snapshots. Delivery coordination supersedes the original date. Shortage decisions contain complete line revisions.

## Goals / Non-Goals

Provide a shared shopping checklist across screen sizes. Leave order status, prices, supplier selection and stock untouched.

## Decisions

Persist a mark per order item and component (original or substitute) with its shortage revision. Group in Python using exact decimals. Use eligible order locks and compare the submitted group snapshot with fresh data before writing. Keep date-specific checks independent. Render server-side with native disclosures, a remaining filter and print CSS.

## Risks / Trade-offs

New shortage revisions reopen affected orders for review. Group mutations lock the selected sourcing queue briefly. Refresh exposes other staff changes. Partial groups show outstanding demand.

## Migration Plan

Create an empty marks table before serving traffic. Restore the prior application and assets on rollback, retaining marks.
