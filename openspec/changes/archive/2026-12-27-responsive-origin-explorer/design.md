## Context
The country profile previously contained every product.
## Goals / Non-Goals
Keep the map stable without changing product queries.
## Decisions
Use a full-width grid row, native details and server-rendered links. Refresh both regions together.
## Risks / Trade-offs
Long lists remain in the DOM. Lazy-load thumbnails.
