# Design

## Context

The homepage and product listing render the same compact header. Its navigation can wrap on narrow screens.

## Goals / Non-Goals

**Goals:** Keep navigation in view during vertical scrolling and preserve keyboard access.

**Non-Goals:** Change navigation routes or introduce the shared header to additional pages.

## Decisions

Use CSS sticky positioning to keep the header in the page flow with an opaque background and stacking above content. Give fragment targets and focusable controls room below the header, accounting for a wrapped mobile navigation. Keep the skip link in front of the header when focused.

## Risks / Trade-offs

The header takes up part of the viewport when users scroll. Keep its existing compact dimensions.
