# Design

## Context

The storefront uses Django templates, Estedad headings and Vazirmatn body text. ProductModel has orderability flags but no structured origin. Drink profiles describe prepared beverages and cannot reliably identify bean provenance.

## Goals / Non-Goals

Support discovery from the landing page through purchase on mobile and desktop. Keep the homepage lightweight. Exclude 3D rendering, country comparisons, quiz scoring changes and new checkout logic.

## Decisions

1. Place a compact illustrated section after the guide banner in templates/home.html. Use a lazy local map preview with reserved dimensions, a heading, one short sentence and a real link to /coffee-origins/. This keeps map scripts off the shopping path.
2. Follow the [approved visual reference](references/origins.png) for the explorer. Reuse the actual storefront header, cream background, espresso text and burnt-orange accents. Place the map on the left and a photo-led profile on the right, with controls above the profile on narrow screens. The image guides composition only. Use accurate geographic boundaries, licensed imagery and live text and products.
3. Add a catalog origin model with unique country code, localized names, notes, minimum and maximum elevation in meters, processing methods, optional photo and publication flag. Validate ordered nonnegative elevations. Add an optional many-to-many product association for blends. Seed four reviewed profiles via data migration without guessing product links. Restrict editing to authorized Django admin users.
4. Render published country links and the selected profile on the server using ?country=ET by default. Enhance those links with local SVG and JavaScript for in-place updates, history and zoom. Keep normal navigation on failure. Use stable country codes and the same server context for enhanced and plain views. No tile service or framework dependency.
5. Query through existing catalog visibility rules plus active and orderable flags, deduplicate results and link to catalog:product-detail. Show the first match and expand the remaining matches on request. Never infer stock from names or hardcode the pictured product.

## Risks / Trade-offs

- Closely spaced African markers can overlap. Offset labels with leader lines and provide a separate country selector.
- Regional traits vary by lot. Label notes as typical and keep product descriptions authoritative.
- Missing imagery or products could leave gaps. Use a local illustration and an explicit empty message.

## Migration Plan

Deploy additive schema and seed data first. Verify profile content and assign real coffees in admin before promoting the link. To roll back, remove public entry points first and preserve assignments before reversing migrations.
