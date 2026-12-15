## Context

The public guide contains 16 complete recipes. Use the existing Persian layout, numeric ratings and estimated caffeine per serving.

## Decisions

- Present temperature, milk, sweetness, bitterness, body, intensity, flavor (chocolate, caramel, plain) and caffeine. Offer an explicit neutral option in each step and keep answers only in browser memory.
- Use weights 4, 3, 2, 2, 1, 2, 3 and 1. Categorical matches get ten points, misses zero. For four ratings use ten minus distance to low, medium or high targets (2, 5, 8). Ignore neutral preferences. Classify caffeine by the midpoint of the recipe range, below 90 mg or at least 90 mg. Explain uncertainty and any mismatch. These are preferences, not dietary guarantees.
- Rank by weighted sum, then temperature match, milk match and ascending slug. For cold and no milk alone Cold Brew wins the tie with Iced Americano. Return three distinct results. Show reasons rather than a percentage. With no preferences offer revision or directory navigation.
- Share one scoring module between questionnaire and result. Pass validated numeric codes via a short-lived URL fragment. Remove quiz fragments with replaceState. Recompute the ranking and render only on the winner. Direct visits, reloads and invalid input show the normal profile. Do not store or log answers.

## Risks and rollback

Profiles are editorial. Check expected rankings when ratings change. Without scripts retain normal navigation. Revert quiz entry, results and route together.
