# Design

## Context

The home route renders `templates/home.html` through Django. It already has Persian RTL, a locally served Vazirmatn font, authentication-aware navigation, and three category links into `/products/?category=…`. The current palette lives in shared Tailwind tokens that other pages use.

## Goals / Non-Goals

**Goals**

- Use the selected [homepage reference](references/selected-homepage.png) as the desktop fidelity target.
- Keep the shopping paths functional while adapting the visual composition for small screens.

**Non-Goals**

- Visual restyling of catalog, account, cart, checkout and admin screens.
- New products, promotions, category records or delivery rules.

## Decisions

1. **Scope warm styling to the homepage.** Use cream surfaces, espresso text and burnt-orange primary actions alongside the existing local Vazirmatn. Build the reference's wide header, right-hand copy, left-hand photo and diagonal image edge in HTML and CSS. At narrow widths, stack copy and photo, simplify the diagonal edge as needed and let the header wrap.
2. **Prepare independent photographic assets.** Use the reference for art direction for one hero image and three category photos. Supply WebP assets from project static files, size them for their display, declare intrinsic dimensions, and prioritize the hero image. Render Persian headings, labels and buttons in HTML. Use a dark gradient behind white labels so they remain readable over each photo.
3. **Reuse working routes.** The product CTA and header product link use `catalog:product-list`. Keep the account and cart links tied to the existing authentication states. Map the display labels `دانه قهوه`, `مواد اولیه`, and `ملزومات کافه` to the current category query values `قهوه`, `مواد اولیه`, and `اقلام مصرفی` respectively. The last label covers the existing consumables collection. Photos illustrate categories and do not imply that individual equipment is in stock.
4. **Describe next-day delivery conditionally.** Mention next-morning delivery for eligible orders in the hero copy. Eligibility and delivery availability remain enforced by the existing checkout.

## Risks / Trade-offs

- The diagonal edge can obscure the subject or crowd the copy. Compare desktop crops with the reference and use a simpler crop on narrow screens.
- A visual category label may differ from its catalog filter value. Verify all three destinations against the seeded catalog.
- Large photos can regress loading and layout stability. Use optimized local assets and verify the hero and category images after the production CSS build.
