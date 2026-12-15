## Context

The public directory already owns 16 bilingual records. Preserve each slug, title, thumbnail and alias. The storefront uses Estedad headings, Vazirmatn body, #faf0e3 paper, #351c10 ink and #a63e0e actions.

## Goals / Non-Goals

Explain the drink at a glance and support home preparation. Keep the page useful without JS. Quiz behavior belongs to add-coffee-taste-quiz.

## Decisions

1. Co-design before coding. Review Mocha desktop and mobile with the owner. Decide photo placement, flavor display, recipe depth and mobile order. Show each remaining drink in review sheets using its real content. Record approval or requested revisions per slug. The following grouping is a starting point only.

| Proposed visual treatment | Drinks awaiting review |
| --- | --- |
| Glass, chocolate and milk layers | mocha, caramel-macchiato |
| Small cup, crema and scale | espresso, double-espresso, macchiato |
| Foam and milk texture | latte, cappuccino, flat-white, cortado |
| Black coffee and preparation vessel | americano, turkish |
| Transparent glass and ice | iced-latte, iced-americano, iced-mocha, iced-caramel, cold-brew |

2. Suggested Mocha reading order: return link, photo beside موکا / Mocha and short sensory description, taste labels with readable values, ingredients for one serving, numbered method, common mistakes and two related links. Stack text and photo on phones. Distinguish iced variants by ingredients and method. Avoid layering graphics for drinks like espresso.
3. Render a single RTL template at /coffees/<slug>/ from local content keyed by existing slug. Reuse storefront header, focus styles and directory grid. Use a single native link per card. Check that filtering still reads names. Share temperature, milk presence and ordinal sweetness, bitterness and body with the future quiz. Document one reference recipe per profile and label scores as approximate.
4. Related drinks are curated valid slugs. Keep the reserved quiz path /coffees/quiz/ out of the profile registry. Restore the directory search on Back where supported.

## Risks / Trade-offs

Small square thumbnails may blur on desktop. Review higher-resolution local crops. Quantities differ by café. Avoid universal nutrition or caffeine claims.

## Migration Plan

Ship profiles and card links together after approval. Revert links and routes together if necessary. No data migration.

## Open Questions

Should ingredients sit beside the photo or below it? Should flavor use words alone or labeled bars? Confirm each photo, composition and mobile crop with the owner.

## Approved rollout

The owner selected the combined design for all drinks and requested a first release of basics. Begin with espresso, americano, latte, cappuccino and mocha. Keep all 16 searchable, linking only published entries. Use labeled flavor bars, a local hero photograph, a schematic cup and a recipe. Stack the summary, photo, quantities, diagram and steps on small screens. Subsequent batches reuse the pattern. All 16 profiles remain the completion target.
