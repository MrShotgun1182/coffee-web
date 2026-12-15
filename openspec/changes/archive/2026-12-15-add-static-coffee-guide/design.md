## Context

Coffee House uses Persian RTL, Estedad and Vazirmatn, ink #351c10, accent #a63e0e and paper #faf0e3. Keep editorial drinks separate from sellable supplies.

## Goals / Non-Goals

Support browsing and name lookup without sign-in. Exclude personalization, detail routes, tracking, prices and staff editing.

## Decisions

- After the main landing content and before the footer, position a brick CTA «دیدن همه قهوه‌ها» below «قهوه محبوبت رو پیدا کن» on the right, with a latte and iced coffee still life on the left. Stack copy first on mobile.
- Use /coffees/ with the existing public shell. Place «راهنمای قهوه‌ها» opposite a noninteractive «تست سلیقه · به‌زودی» notice. Put a full-width labeled search field above the grid. Use four columns on desktop, three and two at intermediate widths and one on narrow phones. Omit arrows, hover lift and hand cursors until details exist.
- Render one card per local record with a stable slug, Persian title, English subtitle, aliases and local image. Reserve image space, crop consistently, and lazy-load below the fold. Use a single versioned data file to avoid migrations and external requests.
- Proposed initial collection of 16 drinks: Espresso, Double Espresso, Americano, Latte, Cappuccino, Mocha, Caramel Macchiato, Espresso Macchiato, Flat White, Cortado, Turkish Coffee, Iced Americano, Iced Latte, Iced Mocha, Iced Caramel Macchiato and Cold Brew. The mockup shows a sample.
- Filter rendered cards by substring on input. Fold case, Arabic ي/ك and Persian ی/ک, whitespace and zero-width non-joiners consistently. Use an accessible result count and keep focus in the field. Without JS the full list remains readable.

## Risks / Trade-offs

Local content requires a release for edits. Validate unique slugs and photo paths in tests. A disabled CTA may confuse visitors, so present the future test as a text notice until it works.
