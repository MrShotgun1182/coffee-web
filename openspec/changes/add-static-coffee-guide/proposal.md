## Why

Visitors who know a drink by name need a direct way to find it. Visitors exploring coffee need recognizable pictures and Persian names without entering the ordering flow described in documents/srs.md.

## What Changes

- Add a Persian landing invitation and a public, searchable directory of popular drinks in Iran.
- Show a preview of the future taste test. Defer questions, scoring, individual pages and card navigation.
- Require approval of both visual concepts before implementation.

## Capabilities

### New Capabilities
- `coffee-guide`: Browse and search a static drink collection from the landing page.

### Modified Capabilities

None.

## Impact

Public Django templates, one read-only route, local photos, storefront styles and a small browser script. No product, account, ordering, database, admin or support changes.
