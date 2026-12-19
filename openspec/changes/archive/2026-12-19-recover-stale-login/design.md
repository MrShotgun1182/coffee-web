## Decisions
Keep middleware rejection and status 403. Only a mismatched login POST token triggers recovery. Never bind rejected credentials. Reuse local destination checks and disable caching. Other failures retain Django handling.

## Risks
Django may change its reason text on upgrade. Fall back to rejection and cover the pinned version with a regression test.
