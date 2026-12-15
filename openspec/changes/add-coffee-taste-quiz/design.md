## Context

Use the approved static drink profiles as the source of truth. This is a preference matcher. Avoid psychological or health claims.

## Goals / Non-Goals

Explain a reproducible suggestion without a login, server-side profile, external service or separate results page. No changes to ordering.

## Decisions

- Proposed Persian sequence: temperature (hot/cold), milk (with/without), sweetness, bitterness and body (low/medium/high). Each allows no preference. Show progress, Back and Restart. Require an explicit selection on each step. Present milk as a taste preference, never an allergy guarantee.
- Use the existing temperature and milk tags plus three levels encoded 0/1/2. For each answered categorical question award 1 for equality or 0 otherwise. For ordinal choices use 1 − abs(choice − profile)/2. Omit neutral answers. Proposed weights in order: 4, 3, 2, 2, 1. Rank by weighted sum divided by active weight. Break ties by temperature match, then milk match if answered, then ascending stable slug. Display reasons from actual matches instead of a percentage. State any unmet temperature or milk preference. Offer to refine or return to the guide when all answers are neutral.
- Example: cold and no milk, all else neutral. Iced Americano and Cold Brew both earn 7/7. Cold Brew wins by slug. A cold milk drink earns 4/7. Verify against final profiles before release.
- Use a static browser questionnaire and a shared pure scoring function. Navigate to the winning canonical path with compact answer codes in a URL fragment. Validate codes, recompute on arrival, remove the fragment with replaceState and display contextual content only for the winner. Keep a plain canonical URL for sharing. No cookies, local storage, analytics events or query strings for answers. Reload after cleanup intentionally restores the plain page. Never render raw fragment text.
- The result panel offers retake and two distinct links to runners-up. Without JS retain the guide and ordinary pages with a clear fallback. Keep /coffees/quiz/ before the generic slug route.

## Risks / Trade-offs

Ordinal ratings are editorial. Review fixtures for bias toward similar drinks. Fragment data can be visible briefly in the address bar. No sensitive questions.

## Migration Plan

Release after all profiles are reachable. Restore the coming-soon notice on rollback and leave direct drink links intact.

## Open Questions

Confirm wording, initial weights and tie examples with the owner before implementation.
