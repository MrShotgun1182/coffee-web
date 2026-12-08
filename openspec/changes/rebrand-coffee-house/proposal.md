# Rebrand the site as Coffee House

## Why

Coffee House is the site's new name and matches the brand of the domain the owner purchased. The latest main branch includes the approved artwork at `logo.png`.

## What Changes

- Use Coffee House in English and «کافی هاوس» in Persian across the storefront, back office, browser titles, and other application-owned branding.
- Use the supplied logo for the storefront header, back-office brand area, and favicon.
- Update current project branding in documentation and tooling metadata, including the frontend package and lockfile.

## Capabilities

### New Capabilities

- `site-branding` defines the brand name, logo placements, and compatibility requirements across the site.

### Modified Capabilities

None.

## Impact

Affects shared Django templates, page title overrides, Django admin branding, static assets, styles, and current project metadata. Domain activation, DNS, and TLS require the exact hostname and deployment configuration and are outside this change. Preserve existing database and deployment identities, URLs, and historical records.
