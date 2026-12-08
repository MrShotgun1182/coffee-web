# Design

## Context

The public site uses Django templates and shared RTL storefront styles. The approved desktop compositions are in the references directory.

## Goals / Non-Goals

**Goals:** Compact shared typography, shorter hero and category links, four desktop product columns, and comfortable reflow on smaller screens.

**Non-Goals:** Changes to ordering, sign-in rules, category filtering, product detail, or database schema.

## Decisions

- Keep the warm palette, typefaces, hero photo, and existing navigation. Use smaller labels and maintain 44 px navigation hit areas.
- Reuse the catalog card template for homepage and catalog. Use the existing public category visibility rules, filter to orderable products, and limit the homepage query before evaluating it.
- Reflow the catalog sidebar above the grid on smaller screens. Render four, three, or two product columns according to available width.

## Risks / Trade-offs

Long product names can wrap to preserve readability. The homepage omits its product section when no visible orderable products exist.
