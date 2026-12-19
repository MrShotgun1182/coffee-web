## Context
The catalog has two levels.
## Goals / Non-Goals
Support optional text values without typed filtering.
## Decisions
JSON lists preserve order. Stable field IDs retain values across renames. Resolve current ancestry at read time.
## Risks / Trade-offs
Removed definitions hide stored values. Product-only pairs remain visible when moving products.
