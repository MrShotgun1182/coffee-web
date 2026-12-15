# Design

## Context

`templates/storefront/header.html` displays «کافه‌وب» and `landing/coffee.svg`. The storefront base template uses that SVG as its favicon. Home, catalog, account, cart, and order templates override page titles with English or Persian versions of the old name. The back office has a separate base template with «کافه‌وب» and a CSS brand mark. Django serves project static files from `static/`, while the supplied `logo.png` is at the repository root.

## Goals / Non-Goals

**Goals**

- Use one source for the English and Persian display names so shared layouts and individual page titles stay consistent.
- Use the owner's logo across each site-owned brand placement and serve it through Django's existing static pipeline.
- Update current project-facing labels while preserving existing deployment and data compatibility.

**Non-Goals**

- DNS, TLS, redirects, and deployment changes for the purchased domain.
- Renaming the remote repository, existing infrastructure identifiers, or historical records.

## Decisions

1. Keep root `logo.png` as the source artwork. Place a web-ready asset derived from it under `static/branding/` and reference it via Django's static tag. Use an appropriately sized favicon derived from the same artwork if the full image is oversized or loses legibility at tab size.
2. Use the existing storefront header and back-office layout. Replace their brand icons and keep the logo's aspect ratio. When adjacent brand text provides the accessible name, use empty image alt text. A linked logo without adjacent text must have an accessible name.
3. Apply the localized brand names through the shared layouts and update page title overrides, existing brand metadata, and the Django admin name. Preserve navigation targets and unrelated category and cart icons.
4. Search the tracked project for English spacing, casing, and separator variants and Persian spellings of the old name. Update active brand copy, documentation, and frontend package metadata. Preserve database identifiers such as `coffee_web` and existing Compose project identities where a rename could disconnect an existing deployment from its volumes.

## Risks / Trade-offs

- The source PNG may be unnecessarily large for the header or favicon. Produce appropriately sized derivatives and verify their legibility.
- The storefront and back office use separate layouts. Verify both, including the mobile sidebar and favicon, so each uses the same brand.
