## Context

The public Persian guide already has 16 server-rendered pages, native links and local search.

## Goals / Non-Goals

Preserve the approved layout and URLs. Enable comparison and later matching without collecting preferences.

## Decisions

- Keep one editorial profile per slug. Rate sweetness, bitterness, body and coffee intensity out of ten. Use zero for absent milk. Store chocolate separately. Do not equate caffeine dose with perceived strength. A future quiz must normalize ratings to its own scale before scoring.
- Use labeled native control groups. OR within each group via an all option, AND across groups and name search. Reset clears all criteria and returns focus.
- Reuse the unique title and introductory copy for server-rendered metadata. Render readable flavor values, serving data and labeled schematic sections with different vessels for cold drinks.
- Estimate one recipe using typical ingredients and plausible ranges. Show preparation including waiting time. Explain shot sizes, milk, toppings and sources of variation beside the numbers.

## Risks / Trade-offs

Ratings are subjective and estimated ranges cannot describe every café. Diagram heights are illustrative. Unscripted visitors retain the full directory.

## Migration Plan

Deploy templates, records and assets together. Revert the feature commit to roll back.
