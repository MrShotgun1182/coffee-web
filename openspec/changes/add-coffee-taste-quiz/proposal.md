## Why

A visitor who cannot name a drink needs a short way to translate preferences into a page that explains what to expect.

## What Changes

- Replace the guide's coming-soon notice with a Persian taste questionnaire.
- Rank the 16 drinks deterministically and open the best match's existing detail page with reasons and alternatives.
- Allow edits and retakes without an account or stored profile.

## Capabilities

### New Capabilities
- `coffee-taste-quiz`: Question flow, ranking and contextual results.

### Modified Capabilities
- `coffee-guide`: Activate the guide entry after detail pages ship.

## Impact

Depends on add-coffee-details and add-static-coffee-guide. Archive the guide baseline before applying the modified requirement. Changes public templates, local scripts and tests. No admin, support, inventory or order changes.
