# Design

## Context

The project uses Django and PostgreSQL in Docker. Existing category actions serialize changes to the hierarchy and expose effective visibility and leaf checks. The agreed display policy extends the SRS active-listing baseline by showing unavailable products belonging to visible categories.

## Goals / Non-Goals

**Goals**

- Provide an administrative product and image workflow and public catalog pages.
- Make the stock-independent ordering rule reusable by the future cart.

**Non-Goals**

- Cart mutation, checkout, stock tracking, and conversion to any payment provider's currency convention.

## Decisions

1. Store whole-toman selling prices and decimal unit size, minimum quantity, and step. Validate whole quantities for pieces and packs. Apply the same unit to all quantity and price fields.
2. Use the category hierarchy lock for both product assignment and category changes that can turn a leaf into a parent. Reject assignment to non-leaves and reject adding a child to an occupied leaf.
3. Filter public reads by effective category visibility. Display products regardless of their two availability flags and calculate ordering eligibility from both.
4. Save image rows as a group in Django Admin. Validate primary selection on the final submitted gallery, keep a partial unique constraint for primary images, and demote the old primary in the same transaction before promoting its replacement. Store uploads in Docker's persistent media volume. Use Django's development media serving locally.
5. The cart change must authenticate a visitor before it mutates the cart and revalidate availability, quantity, and price on the server.

## Risks / Trade-offs

- A gallery may temporarily contain a different primary during a save. Commit the product and inline gallery in one database transaction.
- Hidden categories can expose products through a direct URL unless list and detail share one visibility filter. Use the same repository query for both.

## Migration Plan

Add product and image tables through an additive PostgreSQL migration. Existing accounts and categories do not require data conversion.
