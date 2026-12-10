## Context
The public storefront uses cream backgrounds, dark brown text, burnt orange actions, RTL typography and compact navigation. The approved desktop and mobile references are in `references/`.

## Decisions
- Desktop: image-led split composition with the main photograph on the left; title, optional brand, unit price and a compact quantity/subtotal/cart row on the right. Description follows below.
- Mobile: breadcrumb, title, main image, selectable horizontal thumbnail strip, brand and price, then quantity, subtotal and cart action; description follows.
- Selectable image buttons change the main image and expose the selected state. Use actual images from the existing product gallery, ordered primary first; support one or no image without broken controls.
- Preserve the existing native quantity form and exact subtotal logic, including non-JavaScript form submission.

## Risks
Generated reference imagery and sample copy are illustrative. Render only actual product images and fields. Long titles and many photos must reflow without horizontal page overflow.
