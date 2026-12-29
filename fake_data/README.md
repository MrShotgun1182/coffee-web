# Coffee House development demo

The showcase contains 81 products across 10 parent categories. Each of the
27 visible subcategories has three distinct products. Nine coffees cover
all four origins. The hidden archive belongs to the separate cart test fixture.

## Load or upgrade

Use a development database with DEBUG enabled. After the web container starts,
run these commands from the repository root.

```sh
docker compose exec web python manage.py migrate
docker compose exec web python manage.py seed_showcase --replace
```

Without Compose use the same manage.py commands locally. The initial import
creates 81 products. The optional `--replace` flag removes up to 567 obsolete
variants from the old 648-product showcase. It checks deterministic IDs and
the original product, specification, origin and image metadata against
legacy.sha256. It skips products with orders, favorites, offers or cart lines.
Stored media files remain on disk. Edited or unrelated products and the
separate `seed_demo` cart fixtures can increase the total above 81.

The full command creates three offers, three customers with café profiles,
favorites, carts, suggestions, delivered orders, simulated receipts, invoices
and feedback. It sets up delivery and dummy bank details only when missing.
Never transfer funds. An inactive reviewer has no usable password.
A new current-month league includes enrollment, purchase points and rewards
when no season exists for the month. Existing seasons are preserved.

Save the generated customer passwords from the first run. Reruns keep existing
customer data and passwords. Add `--catalog-only` to skip all activity and settings.
Use a fresh development database for an isolated presentation.

## Contents

- products.json contains the UTF-8 records with prices in toman per selling
  unit, sizes, minimums, steps, availability, brand, description, specifications,
  custom details, origin codes, image paths and Persian alternative text.
- images/ contains original illustrated packaging in WebP, 800 × 560 pixels,
  using the storefront fonts. The command copies these to product media.
- Each SKU and its derived UUID identify one variant. Edit records before
  initial import. Existing category fields are matched by label. The importer
  adds missing local fields and uses «نمونه» for additional custom fields.
  Default category IDs continue to work after display name changes.
- All commercial details and flavor profiles are illustrative. Do not use
  this dataset as a live price list or as verified product information.

Verify the import with `python manage.py test catalog.tests.test_showcase`.

## Local presentation photos

The two seed commands prefer bundled 800 × 560 WebP photos for SKUs in
`photos/index.json` and retain the original artwork for other items.
These are representative photos, not verified pack shots. See photos/CREDITS.md.
Existing installations can refresh just the original seed image records after rebuilding:

```sh
docker compose exec web python manage.py refresh_demo_photos
```

This DEBUG-only command checks the seed UUID, SKU and original primary image
path. It leaves prior files in place and skips custom uploads and refreshed paths.
No download, deletion, migration or reseeding is needed.
