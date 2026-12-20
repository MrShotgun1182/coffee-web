# Presentation catalog

This directory contains 648 fictional sellable variants. Each of the 27
seeded subcategories has eight base products in three sizes. The ten parent
categories display their descendants. The hidden archive used by cart tests
is intentionally excluded. The 72 coffee variants include single origins
and blends linked to ET, KE, CO and BR.

## Load a demo

Use a development database with the standard category hierarchy, the four
origin profiles and DEBUG enabled. From the repository root run

```sh
docker compose up -d --build
docker compose exec web python manage.py seed_showcase
```

Wait for the web service to finish its startup migrations before running the
second command. Without Compose, run `python manage.py migrate` followed by
`python manage.py seed_showcase` in the configured development environment.

The first run on a clean database reports `Created 648 products. Kept 0.`
Reruns skip existing showcase SKUs, preserving edits. No accounts, carts,
orders or passwords are created. The older seed_demo command is optional and
includes intentionally incomplete and unavailable test products. For a clean
presentation use a separate database with only seed_showcase.

## Contents

- products.json contains the UTF-8 records with prices in toman per selling
  unit, sizes, minimums, steps, availability, brand, description, specifications,
  custom details, origin codes, image paths and Persian alternative text.
- images/ contains original illustrated packaging in WebP, 800 × 560 pixels,
  using the storefront fonts. The command copies these to product media.
- Each SKU and its derived UUID identify one variant. Edit records before
  initial import. Existing category fields are matched by label. The importer
  adds missing local fields and stops if a custom field lacks a value.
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
