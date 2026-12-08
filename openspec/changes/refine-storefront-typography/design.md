# Design

## Context

The homepage has its own stylesheet and already serves Vazirmatn from the local static directory. The shared catalog and back-office styles are outside this typography change.

## Goals / Non-Goals

**Goals**

- Give the hero heading and photo-card labels one display weight.
- Keep the heading asset small and serve it alongside the existing font.

**Non-Goals**

- Changes to branding, navigation, page structure, or shopping routes.

## Decisions

- Vendor the official Estedad 8.5 ExtraBold WOFF2 and its SIL Open Font License. One static weight covers the approved use.
- Declare Estedad in the homepage stylesheet with `font-display: swap` and the existing Vazirmatn stack as fallback. Preload the same local asset from the homepage head.
- Use balanced wrapping for the hero title and normal tracking for Persian. Set the hero description to Vazirmatn Regular.

## Risks / Trade-offs

- Font metrics can change line breaks near the layout breakpoint. Check the rendered homepage at representative mobile, tablet, and desktop widths and with the font blocked.
